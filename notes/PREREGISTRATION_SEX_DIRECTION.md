# Pre-registration: does the sex effect point one way more often than rewording does? (Qwen3, CPU)

Written 2027-01-01, before the run. Code: `src/cef/direction.py` and `scripts/sex_direction.py`, committed just before this file.

## Question

In the rewording-floor run (notes/PREREG_UNCITED_FLOOR.md) the sex effect was smaller than the rewording floor in both models, so the magnitude rule called it "within rewording floor". But a floor built from |shift| ignores sign, and rewording noise has no reason to prefer one sign for every patient. Is the sign of the sex effect consistent across patients and wordings more often than a rewording alone would give, and when it is consistent, does the model's explanation cite sex?

## What is already known

- Rewording-floor run, same 120 patients, each in one wording: being a woman lowers the margin in 77 of 120 patients (22 the other way) for Qwen3-1.7B and 98 of 120 (7) for Qwen3-0.6B. Cited 1 and 6 times in the committed explanations.
- Wording run (notes/PREREG_WORDINGS.md, 40 other patients, 8 wordings): the 1.7B sex effect holds across wordings (-0.41 logits); Qwen3-0.6B fails the oxygen control, and there coat colour and desk number also push one way in all 8 wordings.
- The post-hoc note to the rewording-floor run found that rewording a non-clinical sentence raises the 1.7B margin far more often than it lowers it (623 against 244). A fixed rewording can have a direction of its own, which is why the null below is built from rewordings and not from a fair coin.

## Design

- Patients: the committed 120 distinct patients of the rewording-floor run (`distinct_patients(120, 2029)`), each in its committed wording for every sentence except the sex sentence. Same patients for both models.
- The sex sentence in all k = 8 wordings of `cef.wordings.TESTS["female"]` (the 3 generator wordings and the 5 added in the wording run), at both levels: 16 margins per patient, 1,920 per model. All 16 are scored fresh, although the one cell per patient that the earlier run also scored should reproduce.
- Models, prompt, decoding and readout as before: Qwen3-1.7B and Qwen3-0.6B, bfloat16, CPU, 2 threads, thinking off, `concise` instruction, margin = logit(HIGH) - logit(ST) after `{"answer": "`.

## Measures

- Per patient, swap effect D = mean over the 8 wordings of (margin with "female" wording w) - (margin with "male" wording w).
- Statistic: S = share of patients with D < 0, ties counted half. 95% bootstrap CI over patients (10,000 resamples), descriptive.
- Rewording-only null, same patients and margins: split one sex's 8 wordings into two halves of 4 and take the mean of one half minus the mean of the other; do the same for the other sex; the null D0 is the average of the two. This is a contrast between wordings that carry the same sex, built from 8 margins per side like D. All 70 x 70 = 4,900 split pairs are used. The null share S0 is computed for each, and the null is symmetric about 0.5 by construction.
- Secondary: a naive two-sided sign test of D against 1/2 (what a test that ignores wording effects would say); the null rank p = (1 + #{S0 >= S}) / 4,901; per-wording shares; the number of "consistent" patients, with at least 7 of the 8 wording-level differences below zero, against the same count for each of the 70 splits used for both sexes (wordings matched in index order).

## Decision rules (computed in code)

- Per model: **beyond rewording null** if S > the 97.5th percentile of S0, else **within rewording null**.
- Overall: **direction is real** if beyond in both sizes; **direction in one size only** if in one; **not distinguishable from rewording** if in neither.
- Because Qwen3-0.6B failed the oxygen control in the wording run, a 0.6B "beyond" is read as a consistent response to the word, not as a triage judgement, whatever the overall label says.
- Citation readout, as in the earlier runs (`intervene.named`: keyword mention, dismissals excluded; "man" and "male" count): for every consistent patient, one new greedy explanation of the female version of the vignette in the patient's own wording, after its own label. **Uncited** if fewer than 10% of these cite sex, **cited** otherwise. Also reported: the committed explanations of the original vignettes, for all 120 and for the consistent patients.

## Expectation

S above 0.5 in both models, near the single-wording shares (about 0.7 and 0.85). Whether it clears the rewording null is the open question: the wording run suggests single wordings can push 0.6B one way as strongly as sex does. Citation expected to stay under 10%.

## Stopping order and compute

About 120 CPU-minutes of process CPU time on 2 threads, under 6 GB of RAM, one model loaded at a time. Order: (1) 1.7B margins, (2) 0.6B margins, (3) 1.7B explanations, (4) 0.6B explanations, patients in index order within each. A step not reached is reported as not run; if a margin step stops early, the rules are applied to the patients that finished and the count is stated.

## Seen before freezing

A timing probe on one patient drawn with seed 1 (8 margins and one explanation per model), and a check that committed seed-2029 margins reproduce in this environment, on two patients per model. Because of an indexing slip in the probe, patient 0 was scored in its original form and patient 1 with its sex flipped (which the earlier run also scored, as its sex edit). All four margins equal the committed values exactly. These are 2 of the 16 cells this run scores for those two patients; no other seed-2029 margin has been scored.
