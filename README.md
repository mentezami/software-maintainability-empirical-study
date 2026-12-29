# File size and change proneness in Apache Commons

[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.25741522-blue)](https://doi.org/10.5281/zenodo.25741522)

Does a maintainability score help identify files that will change in the next release beyond what source line count already tells us?

This replication package covers **120 releases of 24 Apache Commons libraries**. We compare a specified variant of the Maintainability Index with source line count on files that keep the same path across consecutive selected releases. A change means the sequence of non-comment tokens differs. This outcome measures edits, not maintenance effort.

## Main results

Across 89 transitions with both changed and unchanged files, we averaged results within each library before giving all libraries equal weight.

| Ranking | Mean ROC AUC | Recall at a 20% file budget |
| --- | ---: | ---: |
| Maintainability score, lowest first | 0.8183 | 52.00% |
| Source lines, longest first | 0.8174 | 52.33% |

The paired AUC difference was 0.0009 (95% bootstrap interval −0.0010 to 0.0028). These results do not establish statistical equivalence. The median and line-weighted mean indicated opposite directions of change in nine libraries.

![Library-level rankings by mean AUC](figures/ranking.png)

## Reproduce the analysis

Use Python 3.12. From the repository root on macOS or Linux, run

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python reproduce.py
```

After installation the default run works offline. It checks the frozen files, runs parser tests, recomputes the analyses in a temporary directory and compares the seven textual outputs. It checks that both plots regenerate. Font rendering can vary. Use `python reproduce.py --output ../replication-run` to keep regenerated outputs in a new directory. Platform-specific rounding can affect the release summaries, endpoint changes and size-adjusted correlations. For these fields the checker reports the largest absolute difference and accepts differences of at most 1e-12 with unchanged sign and zero status. Counts, identifiers, remaining statistical outputs and frozen checksums remain exact. Use `python reproduce.py --strict` to require exact text for all seven outputs. Each `--output` run needs a new folder.

To independently reconstruct the measurements from Maven Central, run `python reproduce.py --rebuild`. This downloads 120 source archives, verifies their hashes, and compares the parsed measurements with the frozen CSV before running the analysis. The script uses the saved repository snapshot because live GitHub counts change.

## Repository layout

- [data](data/) contains the archive manifest, screening log and file measurements.
- [src](src/) contains collection, measurement, analysis, plotting and parser tests. Run the wrapper above for the frozen study. The original scripts use the working directory for inputs and outputs.
- [results](results/) contains reference tables and the statistical report.
- [figures](figures/) contains the ranking and evolution plots.
- [Data notes](DATA.md) explain variables and selection criteria.

The sampling frame covers one ecosystem. The file ranking excludes removed and renamed paths. Repository attention was observed once. The source archives remain with their publishers.

## Research status

The research manuscript is currently in preparation.

Version 1.0.0 of the replication package is permanently archived
on [Zenodo](https://doi.org/10.5281/zenodo.25741522).

## License

- **Software and documentation:** [MIT License](LICENSE.txt)
- **Original research data, results, and figures:** [CC BY 4.0](LICENSE-DATA.md)

## Citation

If you use this replication package in your research, please cite:

Entezami, M. (2026). *File size and change proneness in Apache Commons: Replication package* (Version 1.0.0) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.25741522

Machine-readable citation metadata is available in [CITATION.cff](CITATION.cff).