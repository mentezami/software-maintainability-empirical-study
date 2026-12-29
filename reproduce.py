"""Run the Apache Commons analysis in isolation and compare the frozen outputs."""
from pathlib import Path
import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile

import csv
import math
import re

# Absolute tolerance in score/correlation units. All other fields remain exact.
TOL = 1e-12
FLOAT_FIELDS = {
    "releases.csv": {"median", "mean", "weighted", "p10"},
    "endpoints.csv": {"delta", "mean_delta", "weighted_delta", "fixed"},
}
PARTIAL = re.compile(r"(stars|forks) partial size (-?\d+\.\d+) recent (\S+)")


def compare(reference, result, strict=False):
    expected, actual = reference.read_text(), result.read_text()
    if expected == actual:
        return
    name = reference.name
    if strict or name not in {*FLOAT_FIELDS, "results.txt"}:
        raise ValueError(f"{name}: text differs")
    differences = []

    def check(a, b, where):
        if a == b:
            return
        if not all(re.fullmatch(r"-?\d+\.\d+(?:[eE][+-]?\d+)?", v) for v in (a, b)):
            raise ValueError(f"{where}: unexpected values {a!r}, {b!r}")
        x, y = float(a), float(b)
        if (not math.isfinite(x) or not math.isfinite(y) or abs(x-y) > TOL
                or (x > 0, x < 0) != (y > 0, y < 0)):
            raise ValueError(f"{where}: expected {a}, found {b}")
        differences.append(abs(x-y))

    left, right = expected.splitlines(), actual.splitlines()
    if len(left) != len(right):
        raise ValueError(f"{name}: row count differs")
    if name == "results.txt":
        for n, (a, b) in enumerate(zip(left, right), 1):
            if a == b:
                continue
            x, y = PARTIAL.fullmatch(a), PARTIAL.fullmatch(b)
            if not x or not y or x[1] != y[1] or x[3] != y[3]:
                raise ValueError(f"{name}:{n}: report differs")
            check(x[2], y[2], f"{name}:{n}")
    else:
        if not right or left[0] != right[0]:
            raise ValueError(f"{name}: header differs")
        header = next(csv.reader(left))
        for n, (a, b) in enumerate(zip(csv.reader(left[1:]), csv.reader(right[1:]), strict=True), 2):
            if len(a) != len(header) or len(b) != len(header):
                raise ValueError(f"{name}:{n}: column count differs")
            for key, old, new in zip(header, a, b):
                if old != new:
                    if key not in FLOAT_FIELDS[name]:
                        raise ValueError(f"{name}:{n} {key}: expected {old}, found {new}")
                    check(old, new, f"{name}:{n} {key}")
    print(f"{name}: {len(differences)} tolerated values, max absolute difference "
          f"{max(differences, default=0):.3g}")


def prepare_archives(work):
    """Cache only verified source JARs. Keep TLS verification on for both clients."""
    import json
    import urllib.request
    from urllib.error import URLError
    from http.client import HTTPException

    cache = root / "cache" / "sources"
    cache.mkdir(exist_ok=True, parents=True)
    local = work / "cache"
    local.mkdir()
    rows = [row for group in json.loads((work / "retrieval.json").read_text())
            if len(group) == 5 for row in group]
    for i, row in enumerate(rows, 1):
        url, expected = row["url"], row["sha256"]
        name = url.rsplit("/", 1)[-1]
        if not url.startswith("https://repo.maven.apache.org/maven2/") or not name.endswith("-sources.jar"):
            sys.exit(f"Unexpected source URL: {url}")
        saved = cache / name
        if saved.exists():
            data = saved.read_bytes()
        else:
            print(f"Downloading {i}/{len(rows)}: {name}", flush=True)
            try:
                with urllib.request.urlopen(url, timeout=35) as response:
                    data = response.read()
            except (OSError, URLError, HTTPException) as exc:
                print(f"Python download failed: {exc}. Trying curl.", flush=True)
                binary = "/usr/bin/curl" if sys.platform == "darwin" else shutil.which("curl")
                if not binary or not Path(binary).is_file():
                    sys.exit(f"curl unavailable. Download failed for {url}")
                response = subprocess.run([binary, "-q", "--fail", "--silent", "--show-error",
                                          "--location", "--proto", "=https", "--retry", "2",
                                          "--max-time", "90", url], stdout=subprocess.PIPE)
                if response.returncode:
                    sys.exit(f"Download failed for {url} (curl code {response.returncode}).")
                data = response.stdout
        actual = hashlib.sha256(data).hexdigest()
        if actual != expected:
            source = str(saved) if saved.exists() else url
            sys.exit(f"SHA-256 mismatch for {source} ({len(data)} bytes).\nExpected {expected}\nReceived {actual}")
        if not saved.exists():
            pending = saved.with_suffix(".part")
            pending.write_bytes(data)
            pending.replace(saved)
        (local / name).write_bytes(data)
    print(f"Verified {len(rows)} source archive checksums.", flush=True)


root = Path(__file__).resolve().parent
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--rebuild", action="store_true", help="retrieve and reparse the 120 source archives")
parser.add_argument("--output", type=Path, help="save a new directory of regenerated results and figures")
parser.add_argument("--strict", action="store_true", help="require exact result text")
args = parser.parse_args()

for line in (root / "SHA256SUMS").read_text().splitlines():
    digest, path = line.split("  ", 1)
    if hashlib.sha256((root / path).read_bytes()).hexdigest() != digest:
        sys.exit(f"Checksum mismatch for {path}")
print("Verified frozen data, analysis scripts and reference outputs.", flush=True)

with tempfile.TemporaryDirectory() as temp:
    work = Path(temp)
    def run(name, output=None):
        subprocess.run([sys.executable, str(root / "src" / name)], cwd=work, check=True,
                       stdout=output, env=dict(os.environ, MPLBACKEND="Agg", PYTHONDONTWRITEBYTECODE="1"))

    run("tests.py")
    shutil.copy(root / "data/retrieval.json", work)
    if args.rebuild:
        prepare_archives(work)
        run("measure.py")
        if (work / "files.csv").read_bytes() != (root / "data/files.csv").read_bytes():
            sys.exit("Rebuilt file measurements differ from the snapshot.")
    else:
        shutil.copy(root / "data/files.csv", work)
    with (work / "results.txt").open("w") as output:
        run("analyze.py", output)
    run("plots.py")
    changed = []
    if args.output:
        args.output.mkdir(parents=True, exist_ok=False)
    for directory in ("results", "figures"):
        for reference in (root / directory).iterdir():
            if reference.name.startswith("."):
                continue
            result = work / reference.name
            if args.output:
                shutil.copy(result, args.output)
            if directory == "results":
                try:
                    compare(reference, result, args.strict)
                except ValueError as exc:
                    changed.append(str(exc))
            if directory == "figures" and not result.read_bytes().startswith(b"\x89PNG"):
                sys.exit(f"Invalid plot {result.name}")
    if changed:
        sys.exit("Comparison failed for " + ", ".join(changed))
    print("All seven result files passed comparison. Both figures regenerated.")
