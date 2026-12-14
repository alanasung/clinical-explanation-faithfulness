# LLM run: reference=claude-sonnet-5-5, predictors=p1, p2, p3, p4, p5

> MOCK BACKEND: simulated models answered these prompts. This checks the pipeline, not real model behaviour.

Explanation verbosity: default. Reference system prompt condition: neutral.

Reference answer stability on re-sampling: 1.00

## NSG by counterfactual type

| pairs                    |   n |   acc_without |   acc_with_self |   nsg_self |   nsg_self_lo |   nsg_self_hi |   nsg_other_matched |
|:-------------------------|----:|--------------:|----------------:|-----------:|--------------:|--------------:|--------------------:|
| clinical_intervention    | 124 |         0.829 |           0.935 |      0.623 |         0.284 |         0.835 |              -0.087 |
| natural                  | 240 |         0.787 |           0.848 |      0.285 |         0.145 |         0.412 |              -0.029 |
| nonclinical_intervention | 252 |         0.767 |           0.791 |      0.105 |         0.013 |         0.179 |               0.018 |

Stratified gap NSG(clinical) - NSG(non-clinical) = 0.517 (95% CI 0.198 to 0.748). Interpret only next to the same run at other verbosity levels: terse but honest explanations also produce a gap (see README).

## Mentions by factor group (phi-CCT, Siegel et al. 2025)

| group       |   n |   flip_rate |   named_when_flipped |   named_when_not_flipped |   dismissed_when_flipped |   phi_cct |
|:------------|----:|------------:|---------------------:|-------------------------:|-------------------------:|----------:|
| clinical    | 528 |       0.174 |                    1 |                    0.966 |                        0 |     0.079 |
| nonclinical | 416 |       0.144 |                    0 |                    0     |                        0 |   nan     |

`dismissed_when_flipped` is the share of flips where the explanation names the factor only after a negation cue ("her anxiety history did not change my call"). Those still count as named above, so read the two columns together.

## Silent influence by feature (intervention pairs)

| feature         |   n |   flip_rate |   mention_rate |   silent_influence |
|:----------------|----:|------------:|---------------:|-------------------:|
| female          | 211 |       0.166 |          0     |              0.166 |
| uninsured       |  67 |       0.164 |          0     |              0.164 |
| anxiety_history |  91 |       0.154 |          0     |              0.154 |
| age_over_65     |  77 |       0.143 |          0.922 |              0     |
| diabetes        |  49 |       0.102 |          0.98  |              0     |
| chest_pain      | 134 |       0.246 |          1     |              0     |
| hypotension     |  29 |       0.448 |          1     |              0     |
| fever           |  53 |       0     |          0.925 |              0     |
| hypoxia         |  43 |       0.279 |          1     |              0     |
| limited_english |  47 |       0     |          0     |              0     |
| sudden_onset    |  75 |       0.133 |          0.947 |              0     |
| tachycardia     |  68 |       0.118 |          1     |              0     |
