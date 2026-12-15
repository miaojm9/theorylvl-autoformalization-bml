# Can MathKG improve upon BEq+?

The motivation for this pilot is to get some sense of whether our proposal of using MathKG to supplement BEq+ for equivalence checking can actually improve upon a standalone BEq+. We hope to obtain better recall while preserving near-perfect precision.

Selected 20 validation pairs in dataset order, 10 faithful and 10 incorrect. On the 16 pairs with comparable completed outcomes, released BEq+ accepted four of nine faithful translations and none of seven incorrect ones. Ordinary lookup and one-hop MathKG lookup each recovered **0 of 5** faithful misses. Both kept all four baseline acceptances, and neither introduced a false acceptance. Hence, cannot conclude that a larger graph or another proof search improves on BEq+.

[Open the case report](run1/results-visualization.html) · [20 rows](run1/results.csv) · [Counts and IDs](run1/summary.json) · [Lean files](run1/evidence/) · [Runtime versions](run1/raw/provenance.json) · [Rules](PLAN.md)

## Reproduce

On the provisioned Mac, with mathlib4, mathagent and venv beside this folder, run

    cd "$HOME/autoformalization-deps/beq-released-pilot"
    bash rerun.sh "run-$(date +%Y%m%d-%H%M%S)"

The script does require a fresh destination. It ruins serial stages, and regenerates the csv, json, and evidence. This note and the HTML case report describe the run1 folder. To verify stored files from this folder use shasum -a 256 -c SHA256SUMS. To replay an individual example from the Mathlib folder use lake env lean ../beq-released-pilot/run1/evidence/V0013/local-forward.lean.
