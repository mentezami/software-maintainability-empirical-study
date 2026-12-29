## Provenance

The acquisition date is 2026-12-18. retrieval.json is an ordered list of candidate results matching the projects list in collect.py. Each element holds zero to five retrieved archives. The included groups have length five. Empty groups record unsuccessful discovery at the tested coordinates and do not establish an absence of releases. screening.csv maps each group explicitly. The single repository snapshot includes counts plus repository metadata dates. The updated field is the GitHub updated_at field, not an observation date. Only the final release per library enters the attention analysis.

Run src/collect.py only from an empty working directory to repeat discovery. It writes retrieval.json to the working directory. Live counts and availability can change. The frozen manifest is authoritative. Missing downloads or different checksums must be investigated before substituting an archive. The convenience frame is not exhaustive. Coordinates were queried as specified, without aliases or redirects between Maven groups. Some project families have other artifacts outside the frame.

## Data dictionary

- files.csv contains one scorable file version per row. digest identifies source bytes and token_hash identifies the reversed, zero-delimited lexical sequence. loc counts physical lines with tokens. tokens and vocabulary feed volume. complexity counts branches plus one. mi is the raw composite. error=1 indicates an excluded parse.
- releases.csv gives artifact totals, unweighted median and mean, line-weighted mean and 10th percentile. Dates are Maven directory dates. Read version as text. Repeated stars and forks are a single snapshot.
- endpoints.csv gives counts at the initial and final release and their path intersection. delta is the difference in medians. fixed uses shared path sets. Other changes are named by aggregation.
- transitions.csv contains each pair twice, once per change definition. n counts shared paths. changed counts positive labels. mi, size and cc are AUC values. Empty cells indicate single-class outcomes.
- token_hash.csv and digest.csv give within-library means. diff is composite minus size.
- checks.csv contains sensitivity results on informative token transitions. wins includes half credit for ties among equal-line pairs. Recall uses the upper fifth of files rounded up with proportional ties.
- ranking.png and evolution.png are manuscript figures.

No source licenses are transferred. Cite the original projects and artifact versions when redistributing the results.
