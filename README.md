# What separates Claude's protein binders that bound from the ones that didn't?

A reanalysis of [`Anthropic/claude-protein-binder-design`](https://huggingface.co/datasets/Anthropic/claude-protein-binder-design):
1,440 de novo miniprotein binders designed by Claude against 16 protein
targets, each expressed and measured by two independent contract labs.

Of the 1,320 designs with a reliable wet-lab measurement, **354 bound their
target (26.8%)**. This repository asks what distinguishes them.

## TL;DR

- **Which target you aim at matters most.** Hit rate runs from 0% (MBP) to 80%
  (TREM2). Every property below is therefore tested *within* target.
- **Only the structure predictors' confidence scores (ipSAE) separate binders**
  (within-target AUC ≈ 0.73). Sequence properties like length and composition
  carry almost nothing (AUC 0.47–0.56).
- **Those scores say whether a design binds, not how tightly.** Ordering the
  top 10% by ipSAE lifts precision from 26.8% to 44.7% (about 1.6×): useful for
  triage, not as a filter.
- **Retrospective, binding-only, predicted contacts.** See the limitations
  section before quoting any number.

![Hit rate by target](figures/fig1_hit_rate_by_target.png)

Full write-up with the methods explained: [`FINDINGS.md`](FINDINGS.md).

Two follow-ups go deeper than the summary above:

- [`TREM2.md`](TREM2.md) — where on TREM2 the 72 binders actually landed, and
  why that matters for a target where an antibody program has already failed in
  phase 2.
- [`per_target_confidence.md`](per_target_confidence.md) — the ipSAE ≈ 0.73
  headline is an average over two regimes. On 7 of 13 targets the score works;
  on 6 it is indistinguishable from chance. Nothing available before the
  wet-lab results predicts which you are in.

## Questions

1. How does the hit rate vary by target?
2. Does any property of a design — length, amino-acid composition, or the
   confidence of the structure predictors — predict whether it bound?

## Findings

**Target identity dominates.** Hit rate runs from 0% on MBP (0/90) to 80% on
TREM2 (72/90), a spread far beyond sampling noise (χ² = 348, 14 df, p ≈ 1e-65).
Picking the target matters more than anything about the design.

**Design properties carry almost nothing.** Within target, every sequence
property lands between 0.47 and 0.56 AUC. The best of them, binder length, is
0.559 — and once target and a confidence score are in the model, its
coefficient is 0.007 (p = 0.94). Pooling across targets actively misleads:
`frac_charged` reads 0.552 pooled but 0.508 within target.

**Predicted confidence does separate binders.** All ten ipSAE columns sit
between 0.685 and 0.734 within target, led by `ipsae_min_rf3` at 0.734. It is
the only variable that survives the logistic model: 1.79 log-odds per standard
deviation, odds ratio 6.0, p < 0.001. Self-consistency DockQ is weaker and more
scattered (0.534–0.648).

**But those scores say whether, not how well.** Among the 354 binders, the same
scores barely track affinity — Spearman against log KD runs −0.05 to −0.24
pooled, −0.18 to −0.30 within target. A score worth 0.73 AUC for *does it bind*
is close to useless for ranking the binders it finds. This is the distinction
the technical report draws, and it holds on the released data.

**Claude's own ranking carries signal but adds nothing over the raw score.**
Designs ranked 1–10 bound at 36.4% against 22.0% for ranks 11–30, but as a
discriminator the ranking scores 0.675 within target — slightly below all three
predictors the campaign ranked with (0.687, 0.710, 0.712).

**What the score is actually worth: about 1.6× enrichment.** Rank by ipSAE
within target and order only the top 10% and precision reaches 44.7% against a
26.8% baseline, while finding 17% of the binders. Order half and you keep 68%
of the binders at 36.7% precision. Useful for triage, not a filter.

**Expression is real but not the explanation.** The 61 designs that never
expressed bound at 8.2%. Removing them moves the overall rate from 26.8% to
27.7% and shifts every property AUC by under 0.02.

**Binders converge on the same patch of each target.** In 7 of 12 testable
targets, designs that bound agree with each other about which target residues
they contact, significantly more than designs that failed (permutation test,
BH-corrected; largest effects PD-L1 +0.14, TrkA +0.12, RBX1 +0.11 Jaccard).
This survives removing near-identical sequences. It is retrospective and rests
on predicted contacts, not solved structures. Interface *size*, by contrast,
predicts nothing within target — 0.405 pooled, 0.500 within target.

**Duplicate backbones turned out not to matter.** Clustering at 90% identity
leaves 1,292 clusters from 1,320 rows; one-design-per-cluster changes every AUC
by at most 0.01.

## Figures

| | |
|---|---|
| `fig1_hit_rate_by_target.png` | Hit rate per target with 95% Wilson intervals |
| `fig2_properties_vs_binding.png` | Design properties, pooled vs within-target AUC |
| `fig3_confidence_auc.png` | Within-target AUC for 20 confidence scores across 10 structure predictors |
| `fig4_logistic_effects.png` | Logistic effect sizes with target as a fixed effect |
| `fig5_triage_tradeoff.png` | Precision and recall if you order only the top-scoring slice |
| `fig6_epitope_agreement.png` | Epitope overlap among binders vs non-binders, per target |
| `trem2_epitope_map.png` | Contact frequency along TREM2, binders vs non-binders |
| `trem2_discrimination.png` | What separates TREM2 binders from non-binders |
| `per_target_auc.png` | Per-target ipSAE AUC with bootstrap intervals |

## Method, in one paragraph

Hit rate varies from 0% to 80% depending only on which target a design was
aimed at, so target identity is overwhelmingly the strongest signal in the
data. Any other variable will inherit that signal unless target is held fixed.
Every property here is therefore tested **within target**, using a stratified
AUC (the Mann-Whitney statistic computed per target, then pooled weighted by
the binder/non-binder pairs each target contributes) and a logistic model with
target as a fixed effect. The pooled, target-ignoring numbers are reported
alongside, so the difference between the naive and the correct analysis is
visible rather than asserted.

## Running it

```bash
pip install -r requirements.txt
python 00_get_data_and_schema.py    # downloads a 33 MB archive, prints the schema
jupyter nbconvert --execute --to notebook --inplace binder_analysis.ipynb
```

`00_get_data_and_schema.py` pulls only
`protein_binder_design_data_release_docs_tables.zip` (33 MB), which holds all
20 Parquet tables. The full data release is 5.65 GB and the structure and PAE
tier is 74.5 GB; neither is needed for this analysis.

## Files

| | |
|---|---|
| **`FINDINGS.md`** | **The write-up — the findings with the methods explained. Start here.** |
| `00_get_data_and_schema.py` | Downloads the tables and prints dtypes, null counts, value counts and per-target hit rates |
| `binder_analysis.ipynb` | The analysis |
| `TREM2.md` | Follow-up: epitope map of the 72 TREM2 binders, against the published structural biology |
| `per_target_confidence.md` | Follow-up: the per-target breakdown of the confidence-score result, and what fails to explain it |
| `COLUMNS.md` | What each column is, how binding was measured, and the confounds that shape the analysis |
| `requirements.txt` | Pinned-enough dependencies |

## What this analysis cannot tell you

Read the *Limitations* section of the notebook before quoting any number. The
short version: binding only, no function and no solved structures; rows are
sequences rather than independent backbones, so effective sample size is below
the row count; campaign, model and compute budget are confounded with each
other; and the label itself involved human adjudication on roughly one design
in nine.

## Credit

Data and wet-lab results: Anthropic, *Autonomous de novo protein binder design
with Claude*. Dataset CC BY 4.0, scripts MIT. Assays performed by Adaptyv Bio
and Twist Bioscience.

This repository contains analysis code only. It redistributes none of the
dataset.
