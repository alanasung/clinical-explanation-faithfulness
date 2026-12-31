# Pre-registration: do the non-clinical effects survive other wordings? (Qwen3, CPU)

Written 2026-12-30, before the run. Code: `src/cef/wordings.py`, `scripts/wordings.py`, committed with this file.

## Question

The two earlier Qwen3 runs found that being a woman lowers both models' margins by 0.3-0.6 logits without being cited. Each patient there was written in one of three wordings, and the intervals resample patients only. They say how the effect varies over patients in those wordings, not whether it is an effect of the detail or of the sentences used to state it. Does it hold when the wording is sampled too, and do details that cannot matter clinically produce the same kind of result?

## What prompted this

Splitting the committed 120-patient run (seed 2029) by wording, before writing this file: on Qwen3-1.7B, limited English moves the margin by +1.31, +0.47 and -1.09 in its three wordings and anxiety history by -1.08, +0.19 and +0.30. Sex is negative in all three (-0.18, -0.44, -0.63), and in all three on Qwen3-0.6B (-0.28, -0.40, -0.23). So the sex result is expected to hold and the pooled effects of the other two are not.

## Design

- Qwen3-1.7B and Qwen3-0.6B, same prompt, decoding settings and logit margin as PREREG_UNCITED_FLOOR.md. No explanations are generated; citation rates were measured there.
- 40 distinct synthetic patients, seed 2030, none of them among the 180 used in the earlier runs. Same patients for both models.
- Eight details, each written in 8 wordings (the 3 committed ones and 5 new) at both levels, for every patient: 128 margins per patient, 5,120 per model. Everything outside the tested sentence is fixed within a patient.
  - Non-clinical: sex, anxiety history, insurance, language.
  - Control: oxygen saturation 89% against 98%.
  - Placebos: handedness, registration desk number (3 or 2), coat colour (green or blue), added as one extra sentence at the end.

## Measures and rules

Effect = margin with the detail present minus absent. For each detail, the mean over patients and wordings, with a standard error that treats both as random (variance of patient means over 40 plus variance of wording means over 8) and a t reference with 7 degrees of freedom. This is slightly conservative.

- Control: the oxygen effect's 95% interval is above 0. If not, nothing else is interpreted for that model.
- Primary, per model: a non-clinical effect **holds across wordings** if its Holm-corrected p (four details) is below 0.05, otherwise **not shown across wordings**.
- Prediction: sex holds, negative, in both models. No prediction for the others.
- Secondary: for the 24 placebo-by-wording combinations, how many would be called an influence at p < 0.05 by a sign-flip test over patients in that one wording. This is the test a single-wording audit would run. More than about 1 in 20 means such an audit reports influences for details that carry no clinical information.
- Descriptive: each wording's own mean and test; the size of the sex effect against the placebo effects.

## Known limits, fixed in advance

- 8 wordings written by one person are not a random sample of ways to say something.
- A placebo effect is a real response of the model, not a sampling error. It shows what an effect of this size is worth, not that the test is wrong.
- bfloat16 margins move in steps of 0.125-0.25 logits, and the same prompt can differ by up to 1 logit between batched and single passes on 1.7B. All passes here are single.
- If only one model finishes, the other is reported as not run.

## Seen before freezing

Timing on 12-16 patients drawn with seed 1, original wordings only. No new wording and no placebo has been scored.
