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

## What distinguishes the two groups: nothing we could find

The obvious follow-up is whether something about a target predicts which regime
it falls in. If it did, you would know before running a campaign whether the
confidence score is worth trusting. We tested twelve candidates across the
thirteen targets, by Spearman correlation against per-target AUC:

| Candidate | rho | p | q (BH) |
|---|---|---|---|
| Spread of ipSAE within the target (SD) | +0.478 | 0.099 | 0.59 |
| Spread of ipSAE (IQR) | +0.473 | 0.103 | 0.59 |
| Fraction from single-target campaigns | +0.367 | 0.218 | 0.59 |
| Fraction designed by the stronger model | −0.314 | 0.295 | 0.59 |
| Hit rate | +0.300 | 0.320 | 0.59 |
| Number of distinct backbone generators | −0.279 | 0.356 | 0.59 |
| Mean optimization rounds | −0.275 | 0.363 | 0.59 |
| Number of binders | +0.239 | 0.431 | 0.59 |
| Oligomeric target | +0.223 | 0.465 | 0.59 |
| Mean ipSAE level | −0.209 | 0.494 | 0.59 |
| Mean epitope size | −0.082 | 0.789 | 0.86 |
| Spread of binder length | +0.044 | 0.887 | 0.89 |

**Nothing survives correction, and nothing comes close.** The best candidate is
the score's own spread within the target — mechanically sensible, since a score
with no dynamic range cannot rank anything — and it reaches only p = 0.099
uncorrected, q = 0.59. Comparing the two groups directly gives the same verdict:
median SD 0.170 where the score works against 0.113 where it does not, one-sided
p = 0.090 over 7 against 6 targets. And BBF-14 breaks it outright, with one of the
widest spreads in the dataset (SD 0.248) and the worst discrimination (0.406).

A saturation story fails too. Cas9's scores are pinned at the floor — 86% below
0.10, mean 0.050 — and it discriminates at chance, which looks like the
mechanism. But latent GDF-8 has 42% of its designs below 0.10 and the best
discrimination in the dataset, 0.963. Across targets the fraction of designs
pinned at floor or ceiling correlates with AUC at rho = −0.13, p = 0.67.

Thirteen targets is too few to resolve a modest effect, so this is weak evidence
of no relationship rather than evidence of none. But the practical consequence
holds regardless, and it is the point of this section: **there is no property of
a target, a campaign or the score's own distribution, among those available
before the wet-lab results, that tells you whether the confidence score will
work on it.** Validating the score against the first batch of measurements is
not the best option among several. It is the only one.

Candidate statistics are in `target_explanators.csv`; per-target characteristics
in `per_target_characteristics.csv`.
