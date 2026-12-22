# Confidence scores work on some targets and not others

*A follow-up to the main analysis. Belongs in `FINDINGS.md` beside the ipSAE result.*

The headline number in this repository is that predicted confidence separates binders
with a within-target AUC of roughly 0.73, pooled across targets. That number is an
average over a bimodal picture, and the average is misleading in a way worth stating.

![Per-target ipSAE discrimination against hit rate](figures/per_target_auc.png)

*Within-target AUC of ipSAE (ef2fast) for each of the 13 targets with at least three
binders and three failures, with percentile bootstrap 95% intervals over 3,000
resamples per target.*

Computed per target, ipSAE's discrimination runs from **0.406 on BBF-14 to 0.963 on
latent GDF-8** — from worse than chance to near-perfect. Seven of the thirteen
testable targets have an interval lying entirely above 0.5; the other six include it.
On TREM2, VEGF-A, PD-L1 and the rest, the same score is doing completely different
jobs:

| Score separates binders | Score is indistinguishable from chance |
|---|---|
| latent GDF-8 (0.963), TREM2 (0.935), RBX1 (0.827), EGFR (0.770), Nipah-G (0.763), PD-L1 (0.742), IL-7Ra (0.662) | TNFα (0.668), TrkA (0.621), Cas9 (0.497), BHRF1 (0.458), BBF-14 (0.406), VEGF-A (0.548) |

**It does not track how easy the target is.** The obvious hypothesis — that the score
works where the designs mostly succeed — fails: Spearman rho between hit rate and
ipSAE AUC is +0.30 across the 13 targets, p = 0.32. Latent GDF-8 has a 23% hit rate
and the best discrimination in the dataset; VEGF-A has a 60% hit rate and essentially
none. Knowing a target is easy tells you nothing about whether you can trust the
score on it.

**Claude's own ranking behaves the same way, and fails on the same targets.** Per
target it runs from 0.253 (BBF-14) to 0.933 (TREM2), and its per-target AUC
correlates with ipSAE's at rho = +0.81. Eight of thirteen intervals exclude 0.5. The
repository's pooled figure of 0.675 for the ranking, "slightly below the predictors",
is likewise an average: on TREM2 the ranking matches them, on BBF-14 it is
substantially worse than chance.

**Why this matters for the triage claim.** The repository reports about 1.6×
enrichment from ranking by ipSAE within target. That is the expected return if you
apply the score blind to a new target. The per-target numbers say the realised return
is closer to a coin flip on which regime you land in: on half the targets ipSAE is a
genuinely good filter, on the other half it is nearly useless, and nothing available
before the wet-lab results tells you which. A practical reading is that the score
should be trusted per campaign, validated against the first batch of measurements,
rather than trusted as a constant property of the method.

## Caveats

Thirteen targets is a small sample for a correlation, so the rho = +0.30 result is
weak evidence of no relationship rather than evidence of none; a real but modest
association could hide in this data. Per-target groups are small — several have fewer
than 20 binders or fewer than 20 failures — so the individual intervals are wide, and
the split into "works" and "chance" is sharper than the underlying evidence. Two
targets (MBP with no binders, 15-PGDH with one) cannot be tested at all. The numbers
use ipSAE from ef2fast, the strongest single column overall; other predictors give the
same qualitative pattern. The pooled within-target AUC recomputed here for this column
is 0.687 over 17,454 binder/non-binder pairs, consistent with the repository's
reported range.

Per-target numbers are in `per_target_auc.csv`.
