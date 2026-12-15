# Does MathKG help BEq+ recover faithful Lean statements?

[Results for all 20 pairs](run1/results.csv) · [Metrics](run1/summary.json) · [Selection rules](PLAN.md) · [Full experiment and evidence](pilot-evidence.zip)

On 16 comparable ProofNetVerif validation pairs, released BEq+ accepted 4 of 9 faithful translations and 0 of 7 incorrect translations. Neither ordinary lookup nor one-hop MathKG recovered any of the five completed faithful misses. Three baseline timeouts and one malformed input were excluded from comparison.

Download and extract **pilot-evidence.zip**, then open **run1/index.html** in a browser for the case report. The archive includes the full methods note, individual Lean attempts, local replays, diagnostics and checksums. The public copy replaces local home paths with $HOME.

## Reproduce

The archived diagnostics replace the original local home directory with $HOME. The inventory export path and associated checksums reflect this redaction. The original proof scripts and results are unchanged.

For a fresh run, place this folder alongside mathlib4, mathagent and venv at the versions listed above. Install Lean 4.8.0 via Elan and provision the Mathlib cache. From this directory run `bash rerun.sh run2`. To verify saved files run `shasum -a 256 -c SHA256SUMS`.
