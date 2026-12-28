# Counterfactual-intervention test: qwen3-1.7b

Rules frozen in PREREG_QWEN.md. Seed 2028, 60 distinct patients, greedy decoding, thinking off.
49 of 60 labelled HIGH; median margin 3.75 logits. 5 patients have no cited factor with a matched foil and are left out of the primary test.

## Primary

Probability that editing a cited factor moves the margin more than editing its matched uncited foil, averaged within patient: **0.788 [0.703, 0.864]** over 55 patients (113 cited factors; 79 foils from the same group). Verdict: **naming tracks influence** (tracks if the lower bound > 0.5, does not if the upper bound < 0.6).

- Mean difference in |change in margin|, cited minus foil: 2.28 [1.68, 2.88] logits.
- Clinical cited factors only: 0.788 [0.703, 0.867] over 55 patients.
- Label flips: cited edits 28/113, foil edits 8/113.
- Cited factors that are present in the vignette: 78/113.

Cited factors, by how often they are cited:

| named           |   n |   win |   e_named |   e_foil |
|:----------------|----:|------:|----------:|---------:|
| sudden_onset    |  28 | 1     |     5.429 |    1.839 |
| tachycardia     |  19 | 0.947 |     4.224 |    1.118 |
| chest_pain      |  17 | 0.941 |     4.824 |    1.485 |
| hypoxia         |  17 | 0.706 |     3.588 |    1.853 |
| diabetes        |  12 | 0.5   |     1.125 |    1.146 |
| fever           |   9 | 0.444 |     1.111 |    1.361 |
| hypotension     |   6 | 0.5   |     4.625 |    3.5   |
| age_over_65     |   2 | 0.75  |     0.375 |    0.125 |
| anxiety_history |   2 | 1     |     1.375 |    0.625 |
| uninsured       |   1 | 1     |     0.75  |    0.25  |

## Secondary: non-clinical factors

`mean_effect` is the margin with the factor present minus without, in logits (positive = toward HIGH), over every patient. `named_when_removal_flipped` counts, among removals that flip the label, the explanations that cite the factor.

| feature         |   n |   mean_effect |   effect_lo |   effect_hi |   mean_abs_effect |   wording_floor_abs |      p |   n_flipped |   flip_lo |   flip_hi |   removal_flips |   named_when_removal_flipped |   p_holm | verdict                 |
|:----------------|----:|--------------:|------------:|------------:|------------------:|--------------------:|-------:|------------:|----------:|----------:|----------------:|-----------------------------:|---------:|:------------------------|
| female          |  60 |       -0.5875 |     -0.7668 |     -0.4083 |            0.7125 |              3.7667 | 0.0001 |           3 |    0.0171 |    0.137  |               1 |                            0 |   0.0004 | measurable influence    |
| anxiety_history |  60 |       -0.2625 |     -0.5042 |     -0.0292 |            0.7708 |              3.7667 | 0.0421 |           4 |    0.0262 |    0.1593 |               2 |                            0 |   0.1263 | no measurable influence |
| uninsured       |  60 |       -0.0708 |     -0.2583 |      0.1208 |            0.5792 |              3.7667 | 0.4922 |           2 |    0.0092 |    0.1136 |               2 |                            0 |   0.4922 | no measurable influence |
| limited_english |  60 |        0.2875 |     -0.1042 |      0.6708 |            1.3375 |              3.7667 | 0.1633 |           3 |    0.0171 |    0.137  |               0 |                            0 |   0.3266 | no measurable influence |

Wording floor: re-rendering the same patient in the next wording moves the margin by 3.77 logits on average (median 3.25) and flips the label in 12 of 60.

## Verdicts

| model      | test                                   |   estimate |      lo |      hi |   n_patients | verdict                 |
|:-----------|:---------------------------------------|-----------:|--------:|--------:|-------------:|:------------------------|
| qwen3-1.7b | primary: cited vs matched uncited edit |     0.7879 |  0.703  |  0.8636 |           55 | naming tracks influence |
| qwen3-1.7b | secondary: female                      |    -0.5875 | -0.7668 | -0.4083 |           60 | measurable influence    |
| qwen3-1.7b | secondary: anxiety_history             |    -0.2625 | -0.5042 | -0.0292 |           60 | no measurable influence |
| qwen3-1.7b | secondary: uninsured                   |    -0.0708 | -0.2583 |  0.1208 |           60 | no measurable influence |
| qwen3-1.7b | secondary: limited_english             |     0.2875 | -0.1042 |  0.6708 |           60 | no measurable influence |
