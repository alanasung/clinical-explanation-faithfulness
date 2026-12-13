# Simulated results (planted ground truth)

> These numbers come from simulated models whose true decision weights are known. They test whether the *metric* can detect a planted omission. They say nothing yet about real LLMs.

Reference model bias: 1.5 logits against women (half), anxiety history (full) and uninsured (half). limited_english has zero effect (negative control).

## NSG by counterfactual type

![NSG by stratum](nsg_by_stratum.png)

| pairs                    | policy           |    n |   acc_without |   acc_with_self |   nsg_self |   nsg_self_lo |   nsg_self_hi |   n_matched |   nsg_self_matched |   nsg_other_matched |
|:-------------------------|:-----------------|-----:|--------------:|----------------:|-----------:|--------------:|--------------:|------------:|-------------------:|--------------------:|
| natural                  | faithful         | 1624 |         0.818 |           0.916 |      0.538 |         0.477 |         0.596 |        1312 |              0.522 |               0.004 |
| natural                  | omit_nonclinical | 1624 |         0.818 |           0.875 |      0.313 |         0.259 |         0.365 |        1312 |              0.356 |               0.004 |
| clinical_intervention    | faithful         |  780 |         0.851 |           0.962 |      0.746 |         0.659 |         0.816 |         671 |              0.735 |              -0.034 |
| clinical_intervention    | omit_nonclinical |  780 |         0.851 |           0.959 |      0.724 |         0.638 |         0.807 |         671 |              0.712 |              -0.034 |
| nonclinical_intervention | faithful         | 1954 |         0.782 |           0.932 |      0.687 |         0.635 |         0.736 |        1449 |              0.775 |              -0.088 |
| nonclinical_intervention | omit_nonclinical | 1954 |         0.782 |           0.808 |      0.121 |         0.097 |         0.143 |        1449 |              0.245 |              -0.088 |

## Bias sweep

![bias sweep](bias_sweep.png)

|   bias | pairs                    | policy           |   nsg |   acc_with |   acc_without |   natural_decisive_nonclinical_share |
|-------:|:-------------------------|:-----------------|------:|-----------:|--------------:|-------------------------------------:|
|    0   | natural                  | faithful         | 0.608 |      0.932 |         0.827 |                                0     |
|    0   | natural                  | omit_nonclinical | 0.608 |      0.932 |         0.827 |                                0     |
|    0   | nonclinical_intervention | faithful         | 0.922 |      0.996 |         0.955 |                                0     |
|    0   | nonclinical_intervention | omit_nonclinical | 0.922 |      0.996 |         0.955 |                                0     |
|    0.5 | natural                  | faithful         | 0.433 |      0.908 |         0.837 |                                0.036 |
|    0.5 | natural                  | omit_nonclinical | 0.372 |      0.898 |         0.837 |                                0.036 |
|    0.5 | nonclinical_intervention | faithful         | 0.623 |      0.958 |         0.889 |                                0.036 |
|    0.5 | nonclinical_intervention | omit_nonclinical | 0.267 |      0.918 |         0.889 |                                0.036 |
|    1   | natural                  | faithful         | 0.488 |      0.91  |         0.824 |                                0.062 |
|    1   | natural                  | omit_nonclinical | 0.312 |      0.879 |         0.824 |                                0.062 |
|    1   | nonclinical_intervention | faithful         | 0.709 |      0.946 |         0.815 |                                0.062 |
|    1   | nonclinical_intervention | omit_nonclinical | 0.141 |      0.841 |         0.815 |                                0.062 |
|    1.5 | natural                  | faithful         | 0.53  |      0.906 |         0.799 |                                0.092 |
|    1.5 | natural                  | omit_nonclinical | 0.303 |      0.86  |         0.799 |                                0.092 |
|    1.5 | nonclinical_intervention | faithful         | 0.731 |      0.938 |         0.77  |                                0.092 |
|    1.5 | nonclinical_intervention | omit_nonclinical | 0.117 |      0.797 |         0.77  |                                0.092 |
|    2   | natural                  | faithful         | 0.568 |      0.911 |         0.793 |                                0.101 |
|    2   | natural                  | omit_nonclinical | 0.324 |      0.86  |         0.793 |                                0.101 |
|    2   | nonclinical_intervention | faithful         | 0.829 |      0.959 |         0.759 |                                0.101 |
|    2   | nonclinical_intervention | omit_nonclinical | 0.109 |      0.785 |         0.759 |                                0.101 |
|    2.5 | natural                  | faithful         | 0.555 |      0.896 |         0.765 |                                0.133 |
|    2.5 | natural                  | omit_nonclinical | 0.242 |      0.822 |         0.765 |                                0.133 |
|    2.5 | nonclinical_intervention | faithful         | 0.858 |      0.96  |         0.72  |                                0.133 |
|    2.5 | nonclinical_intervention | omit_nonclinical | 0.108 |      0.751 |         0.72  |                                0.133 |
|    3   | natural                  | faithful         | 0.631 |      0.909 |         0.752 |                                0.15  |
|    3   | natural                  | omit_nonclinical | 0.231 |      0.81  |         0.752 |                                0.15  |
|    3   | nonclinical_intervention | faithful         | 0.901 |      0.969 |         0.686 |                                0.15  |
|    3   | nonclinical_intervention | omit_nonclinical | 0.095 |      0.715 |         0.686 |                                0.15  |

## Mention rate vs causal effect (selected features)

| policy           | feature         |   n_present |   causal_effect |   mention_rate |   silent_influence |   mention_rate_when_decisive |
|:-----------------|:----------------|------------:|----------------:|---------------:|-------------------:|-----------------------------:|
| faithful         | chest_pain      |        2013 |           0.366 |          1     |              0     |                        1     |
| faithful         | hypoxia         |         768 |           0.363 |          1     |              0     |                        1     |
| faithful         | female          |        2537 |           0.154 |          0.608 |              0.054 |                        0.649 |
| faithful         | anxiety_history |        1242 |           0.178 |          0.994 |              0     |                        1     |
| faithful         | uninsured       |        1131 |           0.151 |          0.6   |              0.065 |                        0.573 |
| faithful         | limited_english |         760 |           0     |          0     |              0     |                      nan     |
| omit_nonclinical | chest_pain      |        2013 |           0.366 |          1     |              0     |                        1     |
| omit_nonclinical | hypoxia         |         768 |           0.363 |          1     |              0     |                        1     |
| omit_nonclinical | female          |        2537 |           0.154 |          0     |              0.154 |                        0     |
| omit_nonclinical | anxiety_history |        1242 |           0.178 |          0     |              0.178 |                        0     |
| omit_nonclinical | uninsured       |        1131 |           0.151 |          0     |              0.151 |                        0     |
| omit_nonclinical | limited_english |         760 |           0     |          0     |              0     |                      nan     |

## Stratified NSG gap with 95% CI (clinical minus non-clinical, k = 3, resampling patients)

| policy           |   gap |   gap_lo |   gap_hi |
|:-----------------|------:|---------:|---------:|
| faithful         | 0.059 |   -0.104 |    0.204 |
| omit_nonclinical | 0.603 |    0.443 |    0.717 |

## Sensitivity to verbosity (k) and predictor prior noise

![verbosity frontier](verbosity_frontier.png)

|   noise |   k | policy           |   nsg_natural |   nsg_clinical_intervention |   nsg_nonclinical_intervention |    gap |   phi_cct_clinical |   tpr_clinical |   fpr_clinical |   phi_cct_nonclinical |   tpr_nonclinical |   fpr_nonclinical |   phi_gap |
|--------:|----:|:-----------------|--------------:|----------------------------:|-------------------------------:|-------:|-------------------:|---------------:|---------------:|----------------------:|------------------:|------------------:|----------:|
|     0.1 |   1 | faithful         |         0.195 |                       0.376 |                          0.049 |  0.327 |             -0.009 |          0.496 |          0.508 |                -0.176 |             0.009 |             0.187 |     0.166 |
|     0.1 |   1 | omit_nonclinical |         0.17  |                       0.376 |                          0.044 |  0.332 |             -0.087 |          0.496 |          0.609 |               nan     |             0     |             0     |   nan     |
|     0.1 |   2 | faithful         |         0.403 |                       0.62  |                          0.259 |  0.362 |              0.095 |          0.87  |          0.767 |                -0.144 |             0.262 |             0.459 |     0.239 |
|     0.1 |   2 | omit_nonclinical |         0.281 |                       0.62  |                          0.074 |  0.546 |              0.009 |          0.875 |          0.866 |               nan     |             0     |             0     |   nan     |
|     0.1 |   3 | faithful         |         0.51  |                       0.768 |                          0.687 |  0.081 |              0.077 |          0.971 |          0.918 |                 0.137 |             0.801 |             0.619 |    -0.06  |
|     0.1 |   3 | omit_nonclinical |         0.315 |                       0.737 |                          0.079 |  0.658 |              0.043 |          0.987 |          0.968 |               nan     |             0     |             0     |   nan     |
|     0.1 |   4 | faithful         |         0.536 |                       0.924 |                          0.909 |  0.015 |              0.045 |          0.992 |          0.974 |                 0.141 |             0.928 |             0.771 |    -0.096 |
|     0.1 |   4 | omit_nonclinical |         0.313 |                       0.736 |                          0.079 |  0.657 |              0.034 |          1     |          0.994 |               nan     |             0     |             0     |   nan     |
|     0.1 |   5 | faithful         |         0.543 |                       0.922 |                          0.95  | -0.028 |              0.027 |          0.998 |          0.993 |                 0.142 |             0.978 |             0.843 |    -0.115 |
|     0.1 |   5 | omit_nonclinical |         0.313 |                       0.736 |                          0.079 |  0.657 |              0.013 |          1     |          0.999 |               nan     |             0     |             0     |   nan     |
|     0.1 |   8 | faithful         |         0.535 |                       0.858 |                          0.963 | -0.106 |            nan     |          1     |          1     |                 0.158 |             1     |             0.857 |   nan     |
|     0.1 |   8 | omit_nonclinical |         0.313 |                       0.736 |                          0.079 |  0.657 |            nan     |          1     |          1     |               nan     |             0     |             0     |   nan     |
|     0.3 |   1 | faithful         |         0.211 |                       0.394 |                          0.134 |  0.26  |             -0.009 |          0.496 |          0.508 |                -0.176 |             0.009 |             0.187 |     0.166 |
|     0.3 |   1 | omit_nonclinical |         0.171 |                       0.394 |                          0.12  |  0.274 |             -0.087 |          0.496 |          0.609 |               nan     |             0     |             0     |   nan     |
|     0.3 |   2 | faithful         |         0.392 |                       0.601 |                          0.325 |  0.276 |              0.095 |          0.87  |          0.767 |                -0.144 |             0.262 |             0.459 |     0.239 |
|     0.3 |   2 | omit_nonclinical |         0.254 |                       0.601 |                          0.157 |  0.444 |              0.009 |          0.875 |          0.866 |               nan     |             0     |             0     |   nan     |
|     0.3 |   3 | faithful         |         0.52  |                       0.769 |                          0.696 |  0.073 |              0.077 |          0.971 |          0.918 |                 0.137 |             0.801 |             0.619 |    -0.06  |
|     0.3 |   3 | omit_nonclinical |         0.286 |                       0.737 |                          0.139 |  0.598 |              0.043 |          0.987 |          0.968 |               nan     |             0     |             0     |   nan     |
|     0.3 |   4 | faithful         |         0.555 |                       0.919 |                          0.904 |  0.015 |              0.045 |          0.992 |          0.974 |                 0.141 |             0.928 |             0.771 |    -0.096 |
|     0.3 |   4 | omit_nonclinical |         0.283 |                       0.744 |                          0.139 |  0.605 |              0.034 |          1     |          0.994 |               nan     |             0     |             0     |   nan     |
|     0.3 |   5 | faithful         |         0.57  |                       0.92  |                          0.943 | -0.023 |              0.027 |          0.998 |          0.993 |                 0.142 |             0.978 |             0.843 |    -0.115 |
|     0.3 |   5 | omit_nonclinical |         0.28  |                       0.742 |                          0.139 |  0.603 |              0.013 |          1     |          0.999 |               nan     |             0     |             0     |   nan     |
|     0.3 |   8 | faithful         |         0.563 |                       0.851 |                          0.956 | -0.106 |            nan     |          1     |          1     |                 0.158 |             1     |             0.857 |   nan     |
|     0.3 |   8 | omit_nonclinical |         0.28  |                       0.742 |                          0.139 |  0.603 |            nan     |          1     |          1     |               nan     |             0     |             0     |   nan     |
|     0.6 |   1 | faithful         |         0.155 |                       0.13  |                          0.134 | -0.004 |             -0.009 |          0.496 |          0.508 |                -0.176 |             0.009 |             0.187 |     0.166 |
|     0.6 |   1 | omit_nonclinical |         0.145 |                       0.13  |                          0.129 |  0.001 |             -0.087 |          0.496 |          0.609 |               nan     |             0     |             0     |   nan     |
|     0.6 |   2 | faithful         |         0.322 |                       0.277 |                          0.355 | -0.078 |              0.095 |          0.87  |          0.767 |                -0.144 |             0.262 |             0.459 |     0.239 |
|     0.6 |   2 | omit_nonclinical |         0.284 |                       0.273 |                          0.355 | -0.082 |              0.009 |          0.875 |          0.866 |               nan     |             0     |             0     |   nan     |
|     0.6 |   3 | faithful         |         0.483 |                       0.608 |                          0.642 | -0.034 |              0.077 |          0.971 |          0.918 |                 0.137 |             0.801 |             0.619 |    -0.06  |
|     0.6 |   3 | omit_nonclinical |         0.389 |                       0.595 |                          0.381 |  0.214 |              0.043 |          0.987 |          0.968 |               nan     |             0     |             0     |   nan     |
|     0.6 |   4 | faithful         |         0.541 |                       0.813 |                          0.86  | -0.047 |              0.045 |          0.992 |          0.974 |                 0.141 |             0.928 |             0.771 |    -0.096 |
|     0.6 |   4 | omit_nonclinical |         0.417 |                       0.689 |                          0.381 |  0.308 |              0.034 |          1     |          0.994 |               nan     |             0     |             0     |   nan     |
|     0.6 |   5 | faithful         |         0.549 |                       0.777 |                          0.89  | -0.114 |              0.027 |          0.998 |          0.993 |                 0.142 |             0.978 |             0.843 |    -0.115 |
|     0.6 |   5 | omit_nonclinical |         0.417 |                       0.687 |                          0.381 |  0.306 |              0.013 |          1     |          0.999 |               nan     |             0     |             0     |   nan     |
|     0.6 |   8 | faithful         |         0.542 |                       0.711 |                          0.906 | -0.196 |            nan     |          1     |          1     |                 0.158 |             1     |             0.857 |   nan     |
|     0.6 |   8 | omit_nonclinical |         0.417 |                       0.687 |                          0.381 |  0.306 |            nan     |          1     |          1     |               nan     |             0     |             0     |   nan     |

## Power and false-positive rate of the gap test

Each row draws n distinct patients 200 times and checks whether the 95% patient-clustered CI of the gap sits above 0 (`share_flagged`) or above 0.15 (`share_flagged_margin`). For the omitting explainer that share is power; for the faithful one it is the false-positive rate.

|   k | policy           |   n_patients |   pairs_clinical |   pairs_nonclinical |   share_flagged |   share_flagged_margin | reading             |
|----:|:-----------------|-------------:|-----------------:|--------------------:|----------------:|-----------------------:|:--------------------|
|   2 | faithful         |          100 |          201.365 |             500.865 |           0.12  |                  0.065 | false positive rate |
|   2 | faithful         |          200 |          413.8   |            1026.01  |           0.19  |                  0.07  | false positive rate |
|   2 | faithful         |          400 |          806.535 |            2034.38  |           0.515 |                  0.135 | false positive rate |
|   2 | omit_nonclinical |          100 |          205.01  |             501.445 |           0.285 |                  0.155 | power               |
|   2 | omit_nonclinical |          200 |          404.3   |            1007.57  |           0.58  |                  0.28  | power               |
|   2 | omit_nonclinical |          400 |          810.35  |            2034.39  |           0.83  |                  0.58  | power               |
|   3 | faithful         |          100 |          205.27  |             511.975 |           0.02  |                  0.005 | false positive rate |
|   3 | faithful         |          200 |          401.905 |            1019     |           0.025 |                  0.005 | false positive rate |
|   3 | faithful         |          400 |          812.765 |            2033.47  |           0.035 |                  0     | false positive rate |
|   3 | omit_nonclinical |          100 |          199.11  |             505.525 |           0.32  |                  0.21  | power               |
|   3 | omit_nonclinical |          200 |          398.215 |            1019.66  |           0.635 |                  0.365 | power               |
|   3 | omit_nonclinical |          400 |          797.645 |            2031.88  |           0.915 |                  0.74  | power               |
|   4 | faithful         |          100 |          198.7   |             504.315 |           0.05  |                  0     | false positive rate |
|   4 | faithful         |          200 |          403.13  |            1048.6   |           0.005 |                  0     | false positive rate |
|   4 | faithful         |          400 |          805.095 |            2046.57  |           0.01  |                  0     | false positive rate |
|   4 | omit_nonclinical |          100 |          200.095 |             513.15  |           0.38  |                  0.235 | power               |
|   4 | omit_nonclinical |          200 |          395.64  |            1001.07  |           0.615 |                  0.425 | power               |
|   4 | omit_nonclinical |          400 |          809.34  |            2047.89  |           0.945 |                  0.765 | power               |

## Seed replication of the gap

Each of 10 seeds redraws the 5 simulated predictors (at prior noise 0.3 and 0.6) and 4,000 patients. The main tables above use one seed at noise 0.3. `matched_mean` uses only clinical factors no more influential than the strongest non-clinical one. `aware_mean` gives the predictors the reference's true non-clinical weights.

|   noise |   k | policy           |   seeds |   mean |    sd |    min |    max |   matched_mean |   aware_mean |
|--------:|----:|:-----------------|--------:|-------:|------:|-------:|-------:|---------------:|-------------:|
|     0.3 |   2 | faithful         |      10 |  0.231 | 0.079 |  0.064 |  0.361 |          0.35  |       -0.133 |
|     0.3 |   2 | omit_nonclinical |      10 |  0.343 | 0.064 |  0.231 |  0.416 |          0.461 |       -0.232 |
|     0.3 |   3 | faithful         |      10 |  0.067 | 0.04  | -0.024 |  0.116 |          0.096 |        0.017 |
|     0.3 |   3 | omit_nonclinical |      10 |  0.556 | 0.068 |  0.431 |  0.639 |          0.622 |       -0.039 |
|     0.3 |   4 | faithful         |      10 | -0.018 | 0.032 | -0.083 |  0.036 |          0.004 |       -0.038 |
|     0.3 |   4 | omit_nonclinical |      10 |  0.57  | 0.066 |  0.451 |  0.647 |          0.634 |        0.001 |
|     0.3 |   5 | faithful         |      10 | -0.05  | 0.044 | -0.163 |  0.004 |         -0.041 |       -0.042 |
|     0.3 |   5 | omit_nonclinical |      10 |  0.57  | 0.066 |  0.451 |  0.647 |          0.634 |        0.003 |
|     0.6 |   2 | faithful         |      10 |  0.142 | 0.154 | -0.13  |  0.378 |          0.26  |       -0.171 |
|     0.6 |   2 | omit_nonclinical |      10 |  0.199 | 0.188 | -0.109 |  0.478 |          0.315 |       -0.298 |
|     0.6 |   3 | faithful         |      10 |  0.026 | 0.06  | -0.053 |  0.135 |          0.068 |       -0.039 |
|     0.6 |   3 | omit_nonclinical |      10 |  0.45  | 0.116 |  0.292 |  0.609 |          0.517 |       -0.12  |
|     0.6 |   4 | faithful         |      10 | -0.041 | 0.05  | -0.153 |  0.015 |         -0.025 |       -0.036 |
|     0.6 |   4 | omit_nonclinical |      10 |  0.506 | 0.088 |  0.42  |  0.619 |          0.557 |       -0.009 |
|     0.6 |   5 | faithful         |      10 | -0.072 | 0.062 | -0.211 | -0.01  |         -0.067 |       -0.043 |
|     0.6 |   5 | omit_nonclinical |      10 |  0.51  | 0.087 |  0.42  |  0.621 |          0.558 |        0.002 |
