# What's in Anthropic/claude-protein-binder-design

**Verified against the data on 21 Dec 2026.** This started as a read of the
dataset card and technical report, and has since been checked against
`design_summary.parquet` itself: 1,440 rows x 65 columns, and every column
below is present with the type stated. Two small corrections from that check
are marked inline. The per-target table has been replaced with the real
counts.

---

## The table you need

`design_summary` — **1,440 rows, one per design.** This single table answers
both halves of your question.

### Identity and design properties

| Column | Type | What it is |
|---|---|---|
| `uuid` | string | design id |
| `full_name` | string | human-readable design name |
| `design_model` | string, 2 values | which Claude model designed it |
| `campaign` | string, 3 values | Opus 4.8 multi-target, Mythos Preview multi-target, Mythos Preview single-target |
| `target` | string, **16 values** | the protein it was designed against |
| `rank` | int, 1–30 | Claude's own ranking within the campaign |
| `binder_length` | Int64, **56–120** | residues — your length variable. *Correction: the card says 50–120, which was the range requested; the data runs 56–120.* |
| `sequence` | string | the amino-acid sequence — your composition variable |
| `generator` | string, 10 values | backbone generator used |
| `sequence_design_method` | string, 4 values | sequence design method |
| `n_optimization_rounds` | int | optimization rounds |
| `design_model_status` | string, 6 values | whether a design model was retained |

### The label

| Column | Type | What it is |
|---|---|---|
| **`binder_final`** | **bool** | **the integrated binder call — this is your y** |
| `kd_nM_final` | float | KD of record, nM |
| `vendor_agreement` | string, 7 values | how the two labs agreed |
| `mouse_binding_final`, `cyno_binding_final` | string | cross-species binding |
| `mouse_kd_nM_final`, `cyno_kd_nM_final` | float | cross-species KD |

### Raw lab results, Adaptyv Bio

`adaptyv_expression` (4 values, includes a non-expresser class),
`adaptyv_binding` (5 values), `adaptyv_kd_nM`, `adaptyv_kon_per_Ms`,
`adaptyv_koff_per_s`, `adaptyv_kd_is_apparent`, `adaptyv_n_replicates`. *Correction: `adaptyv_kd_is_apparent` is an object column, not a clean bool — it holds None for untested designs.*

### Raw lab results, Twist Bioscience

`twist_expression_mg_per_mL`, `twist_sec_pct_main_peak`, `twist_binding`
(5 values), `twist_kd_nM`, `twist_kon_per_Ms`, `twist_koff_per_s`, plus
off-target and cross-reactivity columns: `twist_mouse_binding`,
`twist_mouse_kd_nM`, `twist_cyno_binding`, `twist_cyno_kd_nM`,
`twist_clec12a_binding`, `twist_clec12a_kd_nM`, `twist_gdf11_binding`,
`twist_gdf11_kd_nM`, `twist_cas9_apo_binding`, `twist_cas9_apo_kd_nM`

### Predicted confidence — your third variable

Two score families, each with one column per structure predictor:

- `ipsae_min_<predictor>` (float32)
- `sc_dockq_<predictor>` (float64) — self-consistency DockQ against the
  designed complex

Predictors: `ef2fast`, `ef2full`, `ptxv2`, `odde`, `afm3`, `boltz2`, `chai1`,
`of3`, `rf3`, `af3of3`. That's 20 confidence columns.

Note the report says pLDDT is not among them; the confidence metrics here are
ipSAE, ipTM, self-consistency DockQ and PAE matrices.

### Epitope

`epitope_residues` (string), `epitope_n_residues` (int, 0–101)

---

## The other 19 tables

The release ships 20 Parquet tables. The card documents only
`design_summary`. Known row counts: `wetlab_measurements` ~10.5k,
`insilico_cofold_predictions` ~114k. There is also a **`column_dictionary`**
table that defines every column in every table — dump that first.

A separate structure tier holds `predictions.parquet` (113,550 rows, one per
predicted model) plus mmCIF structures and PAE matrices. You almost certainly
don't need it.

---

## How binding is encoded

Not a continuous score with a threshold you pick. It is a **boolean call that
two independent labs produced blind, then a fixed rule combined.**

- **Adaptyv:** design cell-free expressed and immobilized on an SPR sensor,
  target flowed as analyte. Single-cycle SPR, five concentrations from 1 µM
  down to 10 nM, 5 min association, no regeneration. Returned results for
  1,296 of 1,320 designs: 336 binders, 899 non-binders, 61 non-expressers.
- **Twist:** design expressed as a human IgG1 Fc fusion in HEK293, captured on
  an anti-Fc SPR array. Target titrated over six three-fold concentrations,
  1 µM to 4.1 nM (150 nM start for SpCas9), 5 min association, 10 min
  dissociation.
- **Twist hit criteria:** at least two dose-ordered concentrations responding
  above reference, curved association, measurable dissociation, plausible
  Rmax, no response on the CLEC12A off-target control, correct target form.
  Fit-quality flags alone did not decide a label.
- **Integrated call:** required agreement between the two labs, or a
  documented trace-level grade. 14 discordant designs were reviewed by hand
  and 6 were called binders. Binders carry high/medium/low confidence grades.
- **Agreement:** the two labs agreed on 89% of the 1,235 designs measured at
  both, Cohen's κ = 0.71.
- **Floor:** roughly 100 pM. Anything tighter is reported as a bound, not a
  measurement.

---

## Counts

| | |
|---|---|
| Designs released | 1,440 |
| Targets attempted | 16 |
| Targets with interpretable results | 15 (mature GDF-8 was inconclusive at both labs) |
| Designs reliably measured | 1,320 (the 120 mature GDF-8 designs drop out) |
| Bound | **354 / 1,320 = 26.8%** |
| Targets with at least one binder | 14 of 15 |

Your 354/1,320 is right.

**Per-target counts, read from the data** (the report's text named only 11 of
the 15; these are all of them):

| Target | Bound / tested | Hit rate |
|---|---|---|
| TREM2 | 72 / 90 | 80.0% |
| VEGF-A | 54 / 90 | 60.0% |
| IL-7Ra | 49 / 90 | 54.4% |
| PD-L1 | 39 / 90 | 43.3% |
| RBX1 | 28 / 90 | 31.1% |
| BHRF1 | 23 / 90 | 25.6% |
| Latent GDF-8 | 14 / 60 | 23.3% |
| TrkA | 20 / 90 | 22.2% |
| Nipah-G | 19 / 90 | 21.1% |
| Cas9 | 10 / 90 | 11.1% |
| EGFR | 10 / 90 | 11.1% |
| TNFa | 12 / 150 | 8.0% |
| BBF-14 | 3 / 90 | 3.3% |
| 15-PGDH | 1 / 30 | 3.3% |
| MBP | 0 / 90 | 0.0% |

Mature GDF-8 holds the remaining 120 designs, all with a null `binder_final`.

**Per-campaign hit rates, read from the data.** *Correction: the `campaign`
column does not split by model the way the report's text does. Its three values
are:*

| campaign | Bound / tested |
|---|---|
| single_target | 160 / 510 (31.4%) |
| multi_target | 192 / 780 (24.6%) |
| single_target_supplementary | 2 / 30 (6.7%) |

Model is a separate column: Mythos Preview 262/840 (31.2%), Opus 4.8 92/480
(19.2%).

---

## What would make the question unanswerable — and doesn't

Nothing kills it. But five things shape how the analysis has to be built, and
getting these wrong is the difference between a project that reads as
competent and one that reads as naive.

1. **Target dominates everything else.** Hit rate runs from 0% to 80% by
   target. If you pool all 1,320 designs and regress binding on length, you
   are mostly measuring which targets happened to be easy. Every property
   effect has to be estimated **within target**, or with target as a fixed
   effect in a logistic model.

2. **Campaign and compute are confounded.** Single-target campaigns got 2.8×
   more compute per target than multi-target ones. Each model × format ×
   target combination was run once. So you cannot separate "better model"
   from "more compute" from "run-to-run noise". State this; don't try to
   solve it.

3. **Rows are sequences, not independent designs.** Sequence variants of one
   backbone sit in the dataset as separate rows. Naive n = 1,320 overstates
   your effective sample size and will make p-values look better than they
   are. Cluster by sequence identity before testing.

4. **Expression is a competing explanation for any property effect.** There
   is a non-expresser class (61 designs at Adaptyv) and Twist reports
   expression mg/mL and SEC main-peak %. A design that didn't express can't
   bind. So a length or composition effect may really be an expression
   effect — check whether it survives conditioning on expression.

5. **The confidence answer is probably "barely".** The report states outright
   that co-folding scores were only weakly tied to affinity and did not flag
   failures in advance. Expect weak AUCs. That is still a real finding and an
   honest one, and "20 confidence columns across 10 predictors, none of which
   separated hits well" is a better interview story than a lucky correlation.
   Report the AUCs and the confidence intervals, not a verdict.

Other limitations the report states, worth carrying into the write-up:
binding only, no function or solved structures, all poses predicted; apparent
rather than true KD for the oligomeric targets (TNFα, VEGF-A, Nipah G, latent
GDF-8, 15-PGDH); most targets are well characterized in the literature, and
some competition results were available to Claude during design.

---

## Scope

The real cost here is not a week. Every column above is in a **33 MB zip**,
the analysis is one Parquet of 1,440 rows, and the whole thing runs on a
laptop. The 5.65 GB and 74.5 GB archives are for people who want structures.

Licensing is clean for a public repo: data CC BY 4.0, scripts MIT. Attribute
Anthropic and link the technical report.
