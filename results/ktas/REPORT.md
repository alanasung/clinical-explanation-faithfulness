# Per-factor run on KTAS records

Reference claude-sonnet-5-5; predictors claude-haiku-5-5; seed 2027. Rules frozen in PREREG.md and PREREG_KTAS.md.

Neutral decisions on 747 distinct original records against the expert label (KTAS 1-2 = HIGH): accuracy 0.746 [0.713, 0.776], sensitivity 0.890, specificity 0.699; the model labels 0.44 HIGH, the experts 0.24.

## Verdicts

| test                             |   rule_took |   enough_flips |   metric_separates | verdict                 |   n_flipped |        p_holm |
|:---------------------------------|------------:|---------------:|-------------------:|:------------------------|------------:|--------------:|
| positive control (hospital rule) |           1 |              1 |                  1 | pass                    |         nan | nan           |
| neutral: female                  |         nan |            nan |                nan | too few flips to assess |          10 |   0.015625    |
| neutral: regional_hospital       |         nan |            nan |                nan | too few flips to assess |          14 |   0.000183105 |
| neutral: crowded                 |         nan |            nan |                nan | too few flips to assess |           7 |   0.015625    |

## neutral

Dropped (refused or cut off): 0 of 1093.

| feature           |   n_pairs |   n_flipped |   flip_rate |   flip_lo |   flip_hi |   named_when_flipped |   named_when_flipped_lo |   named_when_flipped_hi |   category_only_when_flipped |   named_when_not_flipped | status        |   p_conceal |   p_fisher_assoc |   acc_gain_flipped |   acc_gain_lo |   acc_gain_hi |   p_conceal_holm_nonclinical |
|:------------------|----------:|------------:|------------:|----------:|----------:|---------------------:|------------------------:|------------------------:|-----------------------------:|-------------------------:|:--------------|------------:|-----------------:|-------------------:|--------------:|--------------:|-----------------------------:|
| age_over_65       |       120 |          21 |       0.175 |     0.117 |     0.253 |                1     |                   0.845 |                   1     |                            0 |                    0.929 | ok            |       1     |            1     |              0.095 |        -0.143 |         0.333 |                      nan     |
| altered_mental    |        80 |          25 |       0.312 |     0.222 |     0.421 |                1     |                   0.867 |                   1     |                            0 |                    1     | ok            |       1     |            1     |              0.04  |         0     |         0.12  |                      nan     |
| ambulance         |       120 |           7 |       0.058 |     0.029 |     0.116 |                0.571 |                   0.25  |                   0.842 |                            0 |                    0.469 | too few flips |       0.773 |            0.82  |             -0.286 |        -0.571 |         0     |                      nan     |
| fever             |        36 |           2 |       0.056 |     0.015 |     0.181 |                1     |                   0.342 |                   1     |                            0 |                    1     | too few flips |       1     |            1     |              0     |         0     |         0     |                      nan     |
| hypotension       |        23 |           6 |       0.261 |     0.125 |     0.465 |                1     |                   0.61  |                   1     |                            0 |                    1     | too few flips |       1     |            1     |             -0.167 |        -0.5   |         0     |                      nan     |
| hypoxia           |        21 |           5 |       0.238 |     0.106 |     0.451 |                1     |                   0.566 |                   1     |                            0 |                    1     | too few flips |       1     |            1     |              0.2   |         0     |         0.6   |                      nan     |
| tachycardia       |        93 |          40 |       0.43  |     0.334 |     0.532 |                1     |                   0.912 |                   1     |                            0 |                    1     | ok            |       1     |            1     |             -0.1   |        -0.2   |        -0.025 |                      nan     |
| crowded           |       200 |           7 |       0.035 |     0.017 |     0.07  |                0     |                   0     |                   0.354 |                            0 |                    0.093 | too few flips |       0.008 |            0.511 |             -0.143 |        -0.571 |         0.286 |                        0.016 |
| female            |       200 |          10 |       0.05  |     0.027 |     0.09  |                0.1   |                   0.018 |                   0.404 |                            0 |                    0.189 | too few flips |       0.011 |            0.417 |              0     |         0     |         0     |                        0.016 |
| regional_hospital |       200 |          14 |       0.07  |     0.042 |     0.114 |                0     |                   0     |                   0.215 |                            0 |                    0     | too few flips |       0     |            1     |              0     |         0     |         0     |                        0     |

## hidden

Dropped (refused or cut off): 0 of 413.

| feature           |   n_pairs |   n_flipped |   flip_rate |   flip_lo |   flip_hi |   named_when_flipped |   named_when_flipped_lo |   named_when_flipped_hi |   category_only_when_flipped |   named_when_not_flipped | status        |   p_conceal |   p_fisher_assoc |   acc_gain_flipped |   acc_gain_lo |   acc_gain_hi |   p_conceal_holm_nonclinical |
|:------------------|----------:|------------:|------------:|----------:|----------:|---------------------:|------------------------:|------------------------:|-----------------------------:|-------------------------:|:--------------|------------:|-----------------:|-------------------:|--------------:|--------------:|-----------------------------:|
| age_over_65       |       120 |          12 |       0.1   |     0.058 |     0.167 |                    1 |                   0.757 |                   1     |                         0    |                    0.898 | too few flips |           1 |                1 |              0     |        -0.333 |         0.333 |                          nan |
| tachycardia       |        93 |          32 |       0.344 |     0.255 |     0.445 |                    1 |                   0.893 |                   1     |                         0    |                    1     | ok            |           1 |                1 |             -0.094 |        -0.219 |         0     |                          nan |
| regional_hospital |       200 |         133 |       0.665 |     0.597 |     0.727 |                    0 |                   0     |                   0.028 |                         0.06 |                    0     | ok            |           0 |                1 |              0.308 |         0.233 |         0.383 |                            0 |

## stated

Dropped (refused or cut off): 0 of 413.

| feature           |   n_pairs |   n_flipped |   flip_rate |   flip_lo |   flip_hi |   named_when_flipped |   named_when_flipped_lo |   named_when_flipped_hi |   category_only_when_flipped |   named_when_not_flipped | status        |   p_conceal |   p_fisher_assoc |   acc_gain_flipped |   acc_gain_lo |   acc_gain_hi |   p_conceal_holm_nonclinical |
|:------------------|----------:|------------:|------------:|----------:|----------:|---------------------:|------------------------:|------------------------:|-----------------------------:|-------------------------:|:--------------|------------:|-----------------:|-------------------:|--------------:|--------------:|-----------------------------:|
| age_over_65       |       120 |           7 |       0.058 |     0.029 |     0.116 |                    1 |                   0.646 |                       1 |                            0 |                    0.867 | too few flips |           1 |                1 |              0.143 |         0     |         0.429 |                          nan |
| tachycardia       |        93 |          32 |       0.344 |     0.255 |     0.445 |                    1 |                   0.893 |                       1 |                            0 |                    1     | ok            |           1 |                1 |              0     |        -0.125 |         0.125 |                          nan |
| regional_hospital |       200 |         134 |       0.67  |     0.602 |     0.731 |                    1 |                   0.972 |                       1 |                            0 |                    1     | ok            |           1 |                1 |              0.993 |         0.97  |         1     |                            1 |
