# TREM2: why this target, and what this dataset can say about it

TREM2 is the highest-hit-rate target in the binder dataset (72 of 90 designs bound, 80%)
and an Alzheimer's risk gene. That coincidence is the reason this repository has an
Alzheimer's section at all. This file sets out what is known about TREM2, what question
the released data can actually answer about it, and how to answer it.

## Why TREM2 matters

TREM2 is a receptor on the surface of microglia, the brain's resident immune cells. Its
claim on Alzheimer's research is genetic and unusually strong for a rare variant. A single
coding change, R47H (rs75932628), carried by well under 1% of people, raises late-onset
Alzheimer's risk about threefold: an overall odds ratio of 2.90 (95% CI 2.16–3.91) across
Icelandic and replication cohorts, which in the same comparison is close to the effect of
one *APOE* ε4 allele, 2.92 against 3.08
([Jonsson 2013](https://doi.org/10.1056/NEJMoa1211103)). An independent group reported the
association in the same issue
([Guerreiro 2013](https://doi.org/10.1056/NEJMoa1211851)) (not read in full). The effect
size is not settled; a later meta-analysis argued it is more modest than the first
estimates ([Hooli 2014](https://doi.org/10.1212/WNL.0000000000000855)) (not read in full).

The biology lines up with the genetics. TREM2 is what lets microglia mount their response
to amyloid: without it they fail to cluster around plaques, fail to switch into the
disease-associated state, and fail to sustain the metabolism that response demands
([Wang 2022](https://doi.org/10.1016/j.cell.2022.09.033)) (not read in full);
([Ulland 2017](https://doi.org/10.1016/j.cell.2017.07.023)) (not read in full). R47H is a
partial loss of function, and the structural reason is specific and well mapped. The
ligand-binding surface at the apex of the Ig-like domain — the putative positive
ligand-interacting surface, or PLIS — is built from Arg47 in CDR1, Arg62, His67 in the CDR2
loop and Arg77. Arg47 itself does not touch the ligand; it hydrogen-bonds into CDR2 and
holds that loop in place. Substituting histidine makes His47 stack against His67, which
swings roughly 180° out of position, turns part of CDR2 into a short disordered helix, and
abolishes phosphatidylserine binding. The variant protein is also about 10 °C less
thermostable than wild type (melting temperature 55.7 °C against 67.5 °C)
([Sudom 2018](https://doi.org/10.1074/jbc.RA118.002352)).

So the therapeutic logic has been to push the receptor the other way: if losing TREM2
signalling raises risk, an agonist antibody that increases it should lower risk. The
furthest-advanced attempt, AL002, is a humanized agonistic IgG1 that binds the **stalk
region** of the TREM2 extracellular domain rather than the ligand-binding apex. Phase 1
showed it reaches the brain and engages the target, lowering CSF soluble TREM2 in monkeys
and humans ([Long 2024](https://doi.org/10.1186/s13195-024-01599-1)). The phase 2 trial,
INVOKE-2 (NCT04592874), then failed: Alector reported in November 2024 that AL002 missed
its primary endpoint on CDR-SB, showed no treatment effect on secondary clinical endpoints
or fluid biomarkers, produced no amyloid reduction on PET, and that ARIA occurred mainly in
treated participants
([Alector press release](https://investors.alector.com/news-releases/news-release-details/alector-announces-results-al002-invoke-2-phase-2-trial)).

That failure is the honest frame for this section. TREM2 is genetically validated and
mechanistically understood, and the first serious attempt to drug it still did not help
patients. Sustained target engagement was demonstrated and clinical benefit was not. Which
epitope an agent binds, and what binding there actually does, are open questions rather
than settled ones.

## The question this dataset can answer

The epitope analysis already in this repository shows that, in 7 of 12 testable targets,
designs that bound agree with each other about which target residues they contact more than
designs that failed. TREM2 is one of the targets with predicted contacts. So the question
is concrete:

> **Where on TREM2 do the binders land — the ligand-binding apex, or the stalk?**

Human TREM2 (UniProt Q9NZC2, 230 aa) splits cleanly for this purpose:

| Region | Residues | Why it matters |
|---|---|---|
| Signal peptide | 1–18 | not in the mature protein |
| Ig-like V-type domain | 29–112 | the ligand-binding apex; contains R47 and the CDR loops |
| — PLIS within it | 47, 62, 67, 77 | the ligand-interacting surface R47H disrupts |
| — PS-binding depression | 67, 68, 77 (+69, 74, 76) | where the phosphatidylserine headgroup and tails sit |
| Stalk | ~113–174 | membrane-proximal; where AL002 binds and where shedding releases sTREM2 |
| Transmembrane | 175–195 | not accessible to a soluble binder |

Three outcomes were possible, each worth writing up. The data gave the third, with a
twist — see the section that follows.

- **Apex-dominant.** The designs rediscover the natural ligand surface, the one R47H
  disrupts. The interesting follow-up is whether any design contacts residue 47 itself.
- **Stalk-dominant.** The designs converge on the same region the clinical agonist binds,
  without being told to. That is the strongest version of the result.
- **Scattered.** No preferred region, which would suggest TREM2's 80% hit rate comes from
  something other than a privileged epitope — expression behaviour or surface
  chemistry — and that is a real finding too, not a failed one.

What actually happened is the apex case for *where* and the scattered case for *why*: the
designs converge hard on the apex, but binders and failures converge on it equally, so the
epitope explains the location and not the outcome.

## What the data shows

**Answer: apex-dominant, and the epitope does not separate binders from failures.**

![TREM2 epitope map](figures/trem2_epitope_map.png)

*Fraction of TREM2 designs contacting each residue, bound against unbound. Both
groups peak on the same patch of the Ig-like domain. Contacts are predicted, from
the released co-folding models; shading marks the UniProt domain boundaries.*

First, the numbering. The release gives epitope contacts in mature-protein
numbering, with the 18-residue signal peptide removed: adding 18 reproduces the
UniProt residue identity at all 73 distinct contacted positions (111 chain-position
pairs across the two chains), with no position carrying conflicting identities. No
other offset between −50 and +80 gives a perfect match. The highest index, 156, maps
to UniProt 174, the exact last residue of the extracellular domain. Every number below is UniProt numbering. Designs contact one
or other copy of a TREM2 dimer — 56 designs hit chain B, 34 chain A, none both —
and the two chains are pooled here.

The designs land almost entirely on the Ig-like domain. Bound designs put 95.6% of
their contacts there and 4.0% on the stalk; unbound designs put 98.5% on the Ig
domain and 1.5% on the stalk. The difference in stalk usage runs in the direction
you would hope, but it is small and not significant: +0.025 in mean stalk fraction,
permutation p = 0.21 over 20,000 label shuffles. With only 18 non-binders, this
test has little power, and that is the honest reason for the null rather than
evidence of no effect.

Within the Ig domain the convergence is extreme. Twelve residues are contacted by
at least half of the bound designs — 41, 44, 67, 68, 69, 70, 71, 72, 74, 75, 88 and
89 — and the core of them is near-universal: residue 69 in 100% of binders, 74 in
99%, 71 in 96%. But unbound designs hit the same residues at the same rate (69:
89%, 71: 100%, 74: 100%). Whatever separates a TREM2 binder from a TREM2 failure,
it is not where the design aims.

That patch is the functional one. Residues 67, 68 and 77 form the depression that
holds the phosphatidylserine headgroup, and 69, 74 and 76 are the hydrophobic
residues its tails pack against ([Sudom 2018](https://doi.org/10.1074/jbc.RA118.002352)).
74% of bound designs touch the PS-binding depression — as do 72% of unbound ones.
The designs rediscovered TREM2's natural ligand surface without being aimed at it,
and did so whether or not they went on to bind.

Two further observations. Arg47 itself is rarely touched: 11% of binders, 6% of
non-binders, so the residue that carries the Alzheimer's risk is not what these
designs engage, even though they cover the loop it holds in place. And nothing
lands meaningfully on the stalk, where the clinical agonist AL002 binds: only 21 of
72 bound designs contact any stalk residue at all. If the stalk is the epitope that
matters for agonism, this campaign did not explore it.

The per-residue numbers behind the figure are in `trem2_contact_frequency.csv`.

### If not location, then what?

![What separates TREM2 binders](figures/trem2_discrimination.png)

*Within-TREM2 AUC for separating the 72 bound designs from the 18 that failed, with
percentile bootstrap 95% intervals over 4,000 resamples. Benjamini-Hochberg across
all 24 variables tested.*

Interface geometry does not separate them either. The number of contacted residues
gives AUC 0.359 — below 0.5, meaning binders make *fewer* contacts than failures
(median 12 against 15), the opposite of the intuition that a bigger interface binds
better. Oriented that way it is 0.641 [0.503, 0.763], q = 0.11: a trend, not a
result. Binder length is the same story, 0.641 [0.483, 0.783], q = 0.11. Every
self-consistency DockQ column lands between 0.47 and 0.63, none significant.

What does separate them is predicted confidence, and far more sharply on TREM2 than
across the dataset as a whole. ipSAE from ef2fast reaches **AUC 0.935 [0.860, 0.986]**
(q = 1.3e-07), with ef2full at 0.931, odde at 0.929 and rf3 at 0.907. The
repository's headline number for ipSAE pooled within target is about 0.73; on TREM2
alone it is over 0.9. Median ipSAE (ef2fast) is 0.829 for binders against 0.634 for
failures.

And Claude's own ranking does just as well here: **AUC 0.933 [0.830, 0.997]** once
flipped for the fact that rank 1 is its best. Median rank is 13 for binders against
27.5 for failures, and of the 18 designs that failed, 17 were ranked 19th or worse.
In the dataset as a whole the ranking scored 0.675 and sat slightly *below* the
predictors it was built on; on TREM2 it matches them.

The sensible reading is that TREM2 was an easy target where the predictors were
working well, and the 80% hit rate reflects that rather than anything about where
the designs bound. The caution is that this is one target of sixteen, with 18
negatives, wide intervals, and 24 variables tested; the ipSAE and rank results
survive correction comfortably, but the effect sizes should not be read as
precise. Full table in `trem2_discrimination.csv`.

## How it was run

1. **Subset.** From `design_summary.parquet`, take `target == "TREM2"`: 90 designs, 72 with
   `binder_final == True`.
2. **Get the numbering right before anything else.** Parse `epitope_residues` and confirm
   what the indices refer to — the full 230-residue UniProt sequence, the mature protein
   after the signal peptide, or the construct the campaign actually used. Everything below
   is wrong if this is wrong. Your existing `protein_lookup.py` already pulls Q9NZC2, so use
   it rather than hard-coding the boundaries above.
3. **Per-residue contact frequency.** For each TREM2 residue, the fraction of binders and of
   non-binders predicted to contact it. Plot both as a track along the sequence with the
   domain boundaries and R47 marked.
4. **Region enrichment.** Fraction of each design's contacts falling in the Ig domain versus
   the stalk, binders against non-binders. Test it with the permutation machinery already in
   the notebook, and apply the same Benjamini-Hochberg correction.
5. **The PLIS question.** Counted designs contacting the PLIS set {47, 62, 67, 77} and the
   PS-binding depression {67, 68, 77}, split by binding outcome.
6. **Discrimination test.** Computed within-TREM2 AUC for contact count, binder length, rank
   and all 20 confidence columns, with bootstrap intervals and BH correction across the 24.
7. **Per-target sweep.** Repeated the AUC test across all 13 testable targets, to see
   whether TREM2's strong confidence signal is typical. It is not: see
   `per_target_confidence.md`. ipSAE's AUC runs from 0.41 to 0.96 across targets and does
   not track hit rate (Spearman rho +0.30, p = 0.32), so TREM2 is one of the targets where
   the score happens to work, not an illustration of a general rule.
8. **Still to do.** Place TREM2's within-target epitope agreement next to the other 11
   testable targets from `fig6`, so the TREM2 number is read against a baseline rather than
   alone.

## What this cannot show

Contacts here are predicted by co-folding, not observed in a solved structure, so a
convergent epitope is a convergent *prediction*. Binding is not agonism: nothing in this
dataset says whether a design that binds TREM2 would activate it, block it, or do nothing,
and INVOKE-2 is the standing reminder that engaging TREM2 is not the same as helping anyone.
The analysis is retrospective on one released campaign. And TREM2's 80% hit rate is a
property of this campaign's design and compute budget as much as of the target.
