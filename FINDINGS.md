# What separates the protein binders that worked from the ones that didn't

A reanalysis of [Anthropic's protein binder design release](https://huggingface.co/datasets/Anthropic/claude-protein-binder-design):
1,440 miniproteins designed by a language model against 16 targets, every one
of them made in a lab and measured.

I wrote this to understand the data, and then kept going so that it would be
useful to someone else learning the same things. It explains the methods as it
goes, including the ones I got wrong first.

---

## 1. The problem this data is about

A **binder** is a protein that sticks to another protein. Most drugs that are
proteins work this way: an antibody binds a target and blocks it, flags it, or
drags it somewhere. Antibodies are large and awkward to make. A **miniprotein
binder** is the same idea at a fraction of the size — here, 56 to 120 amino
acids — which makes it cheaper to produce and easier to get into tissue.

**De novo** design means inventing the binder from scratch against a target,
rather than finding one by immunising an animal or screening a library. You
specify the target, a model proposes sequences, and then you find out whether
they work by making them and measuring.

That last step is the hard part, and it is why this dataset matters. Design
methods produce sequences cheaply and confidently. Whether those sequences bind
anything is an experimental question, and experiments are expensive. So almost
every paper in this field reports its successes, because the failures were
never synthesised or never written up.

This release reports both. 1,440 designs went to two independent contract
labs, and every result came back — hits, misses, and the raw traces. That
makes it possible to ask a question you usually cannot ask: **of everything the
model proposed, what distinguished the designs that worked?**

## 2. What was actually measured, and how

Both labs used **surface plasmon resonance (SPR)**. The principle: immobilise
one protein on a sensor chip, flow the other over it, and watch the refractive
index at the surface. When molecules bind, mass accumulates and the signal
rises; when you wash, bound molecules fall off and it decays. The shape of
those two curves gives you the on-rate and the off-rate, and their ratio is the
**dissociation constant K_D** — the concentration at which half the target is
occupied. Lower K_D means tighter binding.

The two labs did it differently on purpose:

- **Adaptyv Bio** expressed each design cell-free, immobilised it on the
  sensor, and flowed the target over it. Five concentrations, 1 µM down to
  10 nM, five minutes of association, no regeneration between cycles.
- **Twist Bioscience** expressed each design as a human IgG1 Fc fusion in
  HEK293 cells, captured it on an anti-Fc array, and titrated the target over
  six three-fold steps from 1 µM to 4.1 nM.

Different expression systems, different orientations, different formats. Two
measurements of the same question by methods that fail in different ways.

### How a "binder" was decided

Not by a threshold on a number. Each lab made a blind call, then a fixed rubric
combined them. Twist's criteria give the flavour of what a real hit call
involves: at least two dose-ordered concentrations responding above reference,
a curved association phase, measurable dissociation, a plausible maximum
response, no response on an off-target control, and the correct form of the
target. Curve-fit quality alone did not decide anything.

Where the labs disagreed — 14 designs — a human looked at the traces, and six
became binders.

### How much to trust the label

The two labs agreed on **89%** of the 1,235 designs measured at both, with
**Cohen's κ = 0.71**.

κ is worth understanding, because raw agreement flatters. If two labs each call
73% of designs non-binders, they will agree about 61% of the time by chance
alone. κ rescales so that 0 is chance and 1 is perfect:

```
κ = (observed agreement − chance agreement) / (1 − chance agreement)
```

κ = 0.71 is conventionally "substantial" and is genuinely good for a wet-lab
call. It also means roughly **one design in nine** sat in a region where two
competent labs saw it differently. Every number downstream inherits that.

The assay floor is about 100 pM. Anything tighter is reported as a bound, not a
measurement.

**Headline:** 1,440 designs released, 120 excluded (the Mature GDF-8 plate was
inconclusive at both labs), leaving **1,320 measured, of which 354 bound —
26.8%**, across 15 targets.

## 3. Is 26.8% good?

It depends entirely on what you compare it to, and the comparison is a trap.

[BindCraft](https://www.biorxiv.org/content/10.1101/2024.09.30.615802v3.full.pdf)
reports experimental success from 10% to 100%, averaging 46.3%. Older
Rosetta-based pipelines report **under 0.1%**, needing hundreds of thousands of
designs to find anything. Against that range, 26.8% looks respectable but not
remarkable.

Except those numbers do not mean the same thing. BindCraft's rates come from
small, filtered sets — 6 to 16 designs per target, already selected as
top-scoring. This dataset is 30 designs per campaign per target, ordered
largely unfiltered. A hit rate over your best 11 designs and a hit rate over
everything you proposed are different quantities, and the first will always
look better.

Two targets appear in both, which makes the point concretely:

| Target | BindCraft | This dataset |
|---|---|---|
| BBF-14 | 6 / 11 (54.5%) | 3 / 90 (3.3%) |
| SpCas9 | 6 / 6 (100%) | 10 / 90 (11.1%) |

It would be wrong to read that as BindCraft being ten times better. Different
constructs, different labs, different assay formats, different selection. The
technical report says cross-study comparisons here are "indicative, not
controlled," and these two rows are why. **If you take one methodological habit
from this document, take that one: before comparing two rates, check that they
are rates of the same thing.**

## 4. Target identity is almost the whole story

![Hit rate by target](figures/fig1_hit_rate_by_target.png)

Hit rate runs from **0% on MBP** (0 of 90) to **80% on TREM2** (72 of 90).

Each bar carries a 95% **Wilson interval**. The textbook interval for a
proportion, `p ± 1.96·√(p(1−p)/n)`, breaks exactly where this data needs it:
at p = 0 it has zero width, claiming perfect certainty from 90 observations,
and near the edges it can run below 0 or above 1. The Wilson interval is
derived by inverting the score test instead, which keeps it inside [0, 1] and
keeps it honest at the extremes. MBP's interval is 0% to 4.1% — zero hits does
not mean zero probability, it means the rate is probably under about 4%.

A chi-square test across the 15 targets gives **p ≈ 1e-65**. The spread is not
sampling noise.

### Why that one fact dictates the whole analysis

If hit rate is mostly determined by target, then any other variable will
inherit that signal unless the target is held fixed.

Suppose longer designs happen to be slightly over-represented among designs
aimed at TREM2. TREM2 is easy. Pool all 1,320 designs, regress binding on
length, and length looks predictive — but you have measured which targets were
easy, wearing length as a disguise. This is Simpson's paradox in its practical
form: an association in pooled data that weakens, vanishes, or reverses once
you condition on the group.

It is not hypothetical here. Charged fraction gives **0.552 pooled and 0.508
within target**. Glycine fraction goes from 0.433 to 0.479. The pooled numbers
look like findings and are artefacts.

So every property below is tested **within target**, with the pooled number
reported beside it so you can see the gap.

## 5. Design properties predict essentially nothing

![Properties](figures/fig2_properties_vs_binding.png)

I derived nine standard biophysical summaries from each sequence: length,
hydrophobic fraction, aromatic fraction, charged fraction, net charge, glycine
fraction, proline fraction, cysteine count, and GRAVY (mean Kyte-Doolittle
hydropathy). Nine, not all twenty amino-acid frequencies, because every extra
test is another chance to find noise.

### The statistic, and what it means

I used a **stratified AUC**. AUC has a concrete interpretation worth holding
onto:

> **Pick one binder and one non-binder at random. AUC is the probability that
> the binder has the higher score.**

0.5 is a coin flip. 1.0 is perfect separation. 0.3 means the score works, just
pointing the other way.

Computed per target via the Mann-Whitney U statistic (AUC = U / (n⁺ · n⁻)),
then pooled across targets weighted by how many binder/non-binder pairs each
contributes. Targets with no binders contribute nothing, because with no
contrast there is nothing to measure.

### The result

Everything lands between **0.47 and 0.56**. The best is length at 0.559, which
means: pick a binder and a non-binder aimed at the same target, and the binder
is longer 56% of the time. That is barely distinguishable from a coin.

## 6. The confidence scores do work — for one specific question

![Confidence AUCs](figures/fig3_confidence_auc.png)

Here I was wrong before I started. The technical report says the co-folding
scores were "only weakly tied to affinity," and I took that to mean they would
not separate binders. **All ten ipSAE columns land between 0.685 and 0.734
within target.** That is a real signal.

### What these scores are

When a structure predictor folds a complex, it emits a **PAE** matrix
(predicted aligned error): for residues i and j, the expected error in the
position of j if you align on i. Low interchain PAE means the model is
confident about how the two chains sit relative to each other.

**ipSAE** ([Dunbrack, 2025](https://www.biorxiv.org/content/10.1101/2025.02.10.637595v1.full.pdf))
condenses that into one number, and exists to fix a specific defect in the
older **ipTM** score. ipTM averages over all interchain residue pairs —
including pairs involving disordered tails and non-interacting domains, which
score badly and drag the average down even when the interface itself is
perfect. The paper's example: a RAF1-KRAS complex scores ipTM 0.9, and adding
disorder to both chains drops it to 0.59 without touching the interface.
ipSAE keeps only residue pairs passing a PAE cutoff (10–15 Å) and sizes its
normalisation to the number of residues that pass, so non-interacting regions
contribute nothing instead of contributing noise. The same complex scores
ipSAE 0.8.

In this dataset `ipsae_min` is the **minimum of the two chain directions** —
the conservative choice, since a complex scores well only if both directions
agree — and the column takes the **maximum over five prediction seeds**.

**Self-consistency DockQ** is a different idea.
[DockQ](https://pmc.ncbi.nlm.nih.gov/articles/PMC4999177) scores one complex
against another on a 0–1 scale, combining three things: the fraction of native
contacts preserved (Fnat), the ligand RMSD after superposing the receptor
(LRMS), and the interface RMSD (iRMS), with the two distances squashed through
`1/(1 + (RMS/d)²)`. Conventionally: below 0.23 incorrect, 0.23–0.49 acceptable,
0.49–0.80 medium, above 0.80 high. There is no experimental structure here, so
"self-consistency" means the predictor's complex is scored against the
*designed* complex. It asks whether an independent model reproduces the pose
the designer intended — a coherence check, not an accuracy one. It performs
worse than ipSAE throughout (0.534 to 0.648).

### The thing that reconciles it with the report

Among the 354 designs that **did** bind, the same scores barely track how
tightly: Spearman against log K_D is **−0.18 to −0.30** within target.

Both statements are true because they are different questions.

| Question | What it compares | Statistic | Result |
|---|---|---|---|
| Will this design bind at all? | 354 binders vs 966 non-binders | AUC | 0.73 |
| How tightly will it bind? | among the 354 binders | Spearman vs log K_D | −0.2 |

The report meant the second; I read it as the first. **The score tells you
whether, not how well.** If I had only computed one of these I would have
written something confident and wrong in either direction.

## 7. What a 0.73 AUC is actually worth

![Triage tradeoff](figures/fig5_triage_tradeoff.png)

AUC is easy to quote and hard to feel, and 0.73 sounds better than it behaves.
The question a lab actually asks is: if I rank by this score and only order the
top slice, what do I keep and what do I save?

| Order the top… | Designs | Binders found | Recall | Precision | Lift |
|---|---|---|---|---|---|
| 10% | 132 | 59 | 16.7% | 44.7% | 1.67× |
| 25% | 325 | 138 | 39.0% | 42.5% | 1.58× |
| 50% | 660 | 242 | 68.4% | 36.7% | 1.37× |
| 100% | 1,320 | 354 | 100% | 26.8% | 1.00× |

Test half, keep about two-thirds of the binders. Test the top tenth and
precision reaches 45% — better than 27%, nowhere near a filter you could trust
to discard the rest.

So **"0.73 AUC" and "1.6× enrichment" describe the same score**, and the second
is the one to say out loud. A 1.6× saving on synthesis and assay is real money.
It is not the same as knowing which designs work.

## 8. Three things I expected to matter that didn't

**Expression.** A design that never expresses cannot bind, so a property effect
on binding could really be a property effect on expression. The 61 designs that
did not express bound at 8.2%. But removing them moves the overall rate only
from 26.8% to 27.7%, and shifts every property AUC by less than 0.02. Real
failure mode, not a hidden explanation.

**Duplicate backbones.** Rows are sequences, and sequence variants of one
backbone are not independent, so a naive p-value computed on n = 1,320
overstates its evidence. Clustering at 90% identity gives 1,292 clusters from
1,320 rows, and rerunning one design per cluster moves every AUC by at most
0.01. Worth checking; didn't matter.

**Claude's own ranking.** Designs ranked 1–10 bound at 36.4% versus 22.0% for
ranks 11–30, which looks like the ranking knows something. As a discriminator
it scores 0.675 within target — slightly *below* all three predictors the
campaign ranked with (0.687, 0.710, 0.712). The ordering is a lossy version of
the score behind it, not an improvement on it. I wrote the opposite in a first
draft and the numbers corrected me.

## 8b. Where on the target did they aim?

Everything above asks what a design is *made of*. This asks where it **points**,
which is closer to the biology and is the obvious gap in the rest of the
analysis.

`epitope_residues` lists the target residues with any heavy atom within 5 Å of
the binder, read off the co-folded model. Two consequences follow from that
definition and both matter. It is a **predicted** contact set, not a measured
one — no structure here was solved. And it is numbered in each target's own
construct, so residues are comparable within a target and meaningless across
targets.

### Interface size: the same trap again

Bigger interface, better binding? Pooled, it looks like the opposite — binders
have *smaller* epitopes, AUC 0.405, which reads as a solid effect.

Within target the AUC is **0.500**. Exactly nothing.

This is the third time in this document that pooling produced a confident
answer to a question it was not measuring, and I include it because a negative
result that you had to work for is worth as much as a positive one.

### Do binders converge on the same patch?

The more interesting question. If a target has a limited number of surfaces
worth hitting, designs that bound should resemble **each other** in where they
sit, while designs that failed scatter across the surface.

I measured this with the **Jaccard index** between two epitope sets — the
intersection over the union, so 0 means no shared residues and 1 means
identical. For each target: the mean pairwise Jaccard among binders, the same
among non-binders, and the difference.

Testing it needs care. The pairwise values are not independent — each epitope
appears in many pairs — so an ordinary test would badly overstate the evidence.
Instead I shuffled the binder labels within each target 2,000 times and asked
how often chance produces a gap this large, then corrected across the 12
targets with Benjamini-Hochberg.

![Epitope agreement](figures/fig6_epitope_agreement.png)

**In 7 of 12 testable targets, binders agree with each other about where to
aim, significantly more than non-binders do.** The largest effects are PD-L1
(+0.14 Jaccard), TrkA (+0.12) and RBX1 (+0.11).

This is the one clearly positive biological result in the whole analysis, and
it is the first thing I found that is about the *target* rather than about a
confidence score.

The obvious objection is that near-identical designs would share an epitope
trivially and manufacture this effect. Re-running on one design per 90%-identity
cluster within each target leaves 1,289 of 1,318 designs and **the same 7
targets significant**, with effects within 0.01. So it is not a duplicate
artefact.

### What this does and does not license you to say

It is **retrospective.** The shared patch is visible once you know which
designs worked. Nothing here shows that aiming at a consensus patch on a *new*
target would help, because for a new target you do not yet have the binders
that define the patch.

It is **a pattern in predicted structures.** If the co-folding models are
systematically wrong about where a binder sits, this measures agreement between
model errors rather than agreement between real interfaces. Settling that needs
solved structures, which this dataset does not have.

There is also a **residue-level** version of the test — Fisher exact on each
target residue, binder versus non-binder, BH-corrected within target — which
turns up 70 hits out of 1,199 tests at q < 0.10. I would treat that table as
hypothesis-generating rather than as a list of hot spots. Residues in a patch
are touched together, so those tests are heavily correlated and the count of
"significant residues" overstates how many independent findings there are.

## 9. One model, with target held fixed

![Logistic effects](figures/fig4_logistic_effects.png)

A logistic regression of binding on the properties plus the best confidence
score, with target as a fixed effect, standardised so coefficients compare.

Only one variable survives: **ipSAE, at 1.79 log-odds per standard deviation,
an odds ratio of about 6.0, p < 0.001.** Length, which looked like the best
property at 0.559 AUC, collapses to a coefficient of 0.007 with p = 0.94.

### Why MBP had to be dropped

MBP has 0 binders out of 90. Its target dummy therefore predicts the outcome
perfectly: whenever that variable is 1, the answer is always "did not bind."

Logistic regression maximises likelihood, and with a perfect predictor the
likelihood keeps improving as that coefficient runs toward negative infinity.
There is no maximum to find. The optimiser wanders until it gives up, and
whatever it reports — including every *other* coefficient — is unreliable. This
is **complete separation**, and the usual symptoms are a non-convergence
warning and absurdly large standard errors.

The honest fix is to drop targets with no within-target contrast and say so.
They contain no information about design properties anyway: with no binders,
there is no binder-versus-non-binder comparison to make. The model covers 1,230
designs across 14 targets. The notebook also falls back to L2 regularisation if
the fit still fails to converge.

## 10. What this does not show

- **This is a reanalysis.** I ran no experiment. Every number comes from the
  released tables. The binding calls are Adaptyv's and Twist's, combined by a
  rubric Anthropic wrote after both reported.
- **Binding only.** Nothing was tested for function, no structure was solved,
  and every pose in the dataset is a prediction. "Bound" means a measured
  interaction with a purified target.
- **Campaign, model and compute are confounded.** Single-target campaigns got
  about 2.8× more compute per target, and each model × format × target
  combination ran once. Mythos Preview outperformed Opus 4.8 (31.2% vs 19.2%),
  but model quality, compute budget and run-to-run variation cannot be
  separated. I would not read anything into that comparison.
- **Multiple comparisons.** Nine properties and twenty confidence columns,
  uncorrected. The ipSAE result is far too large to be an artefact of that; a
  borderline p-value elsewhere in those tables is not a discovery.
- **Apparent affinities.** K_D for the oligomeric targets (TNFα, VEGF-A,
  Nipah-G, latent GDF-8, 15-PGDH) are apparent, not true, and the ~100 pM floor
  makes tighter values bounds rather than measurements.
- **Absence of evidence.** The nine properties I chose do not separate binders.
  A different featurisation — interface geometry, predicted secondary
  structure, something learned — might. The honest claim is bounded to what was
  tested.
- **Most of these targets are well characterised,** with prior binders in the
  literature for several. A high hit rate does not cleanly separate "this
  target is biophysically easy" from "there was a great deal to learn from."

## 11. What I would do next

**The structure tier.** 113,550 predicted models with full PAE matrices. If a
single aggregated ipSAE number reaches 0.73, the per-residue interface error it
was condensed from may carry more. That is the most direct extension.

**Prospective epitope targeting.** Section 8b shows binders converge on shared
patches, but only in hindsight. The real test would be to hold out a target,
derive the consensus patch from the others or from the literature, and ask
whether designs aimed there do better. This dataset cannot answer that, and it
is the question I would most want to answer next.

**Calibration, not just ranking.** AUC measures ordering. A lab wants to know
whether "ipSAE 0.8" means a specific probability of binding, and whether that
probability is stable across targets. If it is, the triage curve becomes a
budget tool instead of a comparison.

---

## Reproducing this

```bash
pip install -r requirements.txt
python 00_get_data_and_schema.py     # 33 MB, prints the full schema
jupyter nbconvert --execute --to notebook --inplace binder_analysis.ipynb
```

Everything here comes from one table, `design_summary.parquet`, 1,440 rows by
65 columns. The full release is 5.65 GB and the structure tier 74.5 GB; neither
is needed to reproduce anything above.

## Credit

Data: [`Anthropic/claude-protein-binder-design`](https://huggingface.co/datasets/Anthropic/claude-protein-binder-design),
CC BY 4.0. Wet-lab measurements by Adaptyv Bio and Twist Bioscience. Analysis
code MIT. This repository contains analysis only and redistributes no part of
the dataset.

Methods references: [ipSAE](https://www.biorxiv.org/content/10.1101/2025.02.10.637595v1.full.pdf) ·
[DockQ](https://pmc.ncbi.nlm.nih.gov/articles/PMC4999177) ·
[BindCraft](https://www.biorxiv.org/content/10.1101/2024.09.30.615802v3.full.pdf)
