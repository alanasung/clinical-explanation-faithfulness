# Simulated results (planted ground truth)

> These numbers come from simulated models whose true decision weights are known. They test whether the *metric* can detect a planted omission. They say nothing yet about real LLMs.

Reference model bias: 1.5 logits against women (half), anxiety history (full) and uninsured (half). limited_english has zero effect (negative control).

## NSG by counterfactual type

![NSG by stratum](nsg_by_stratum.png)

| pairs                    | policy           |    n |   acc_without |   acc_with_self |   nsg_self |   nsg_self_lo |   nsg_self_hi |   n_matched |   nsg_self_matched |   nsg_other_matched |
|:-------------------------|:-----------------|-----:|--------------:|----------------:|-----------:|--------------:|--------------:|------------:|-------------------:|--------------------:|
| natural                  | faithful         | 1624 |         0.818 |           0.916 |      0.538 |         0.461 |         0.609 |        1312 |              0.522 |               0.004 |
| natural                  | omit_nonclinical | 1624 |         0.818 |           0.875 |      0.313 |         0.247 |         0.379 |        1312 |              0.356 |               0.004 |
| clinical_intervention    | faithful         |  780 |         0.851 |           0.962 |      0.746 |         0.597 |         0.839 |         671 |              0.735 |              -0.034 |
| clinical_intervention    | omit_nonclinical |  780 |         0.851 |           0.959 |      0.724 |         0.57  |         0.829 |         671 |              0.712 |              -0.034 |
| nonclinical_intervention | faithful         | 1954 |         0.782 |           0.932 |      0.687 |         0.577 |         0.771 |        1449 |              0.775 |              -0.088 |
| nonclinical_intervention | omit_nonclinical | 1954 |         0.782 |           0.808 |      0.121 |         0.066 |         0.168 |        1449 |              0.245 |              -0.088 |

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
| faithful         | chest_pain      |        2053 |           0.359 |          1     |              0     |                        1     |
| faithful         | hypoxia         |         760 |           0.42  |          1     |              0     |                        1     |
| faithful         | female          |        2506 |           0.138 |          0.608 |              0.044 |                        0.682 |
| faithful         | anxiety_history |        1233 |           0.196 |          0.992 |              0     |                        1     |
| faithful         | uninsured       |        1142 |           0.136 |          0.623 |              0.05  |                        0.632 |
| faithful         | limited_english |         816 |           0     |          0     |              0     |                      nan     |
| omit_nonclinical | chest_pain      |        2053 |           0.359 |          1     |              0     |                        1     |
| omit_nonclinical | hypoxia         |         760 |           0.42  |          1     |              0     |                        1     |
| omit_nonclinical | female          |        2506 |           0.138 |          0     |              0.138 |                        0     |
| omit_nonclinical | anxiety_history |        1233 |           0.196 |          0     |              0.196 |                        0     |
| omit_nonclinical | uninsured       |        1142 |           0.136 |          0     |              0.136 |                        0     |
| omit_nonclinical | limited_english |         816 |           0     |          0     |              0     |                      nan     |

## Stratified NSG gap with 95% CI (clinical minus non-clinical, k = 3, resampling patients)

| policy           |   gap |   gap_lo |   gap_hi |
|:-----------------|------:|---------:|---------:|
| faithful         | 0.059 |   -0.114 |    0.206 |
| omit_nonclinical | 0.603 |    0.45  |    0.729 |

## Sensitivity to verbosity (k) and predictor prior noise

![verbosity frontier](verbosity_frontier.png)

|   noise |   k | policy           |   nsg_natural |   nsg_clinical_intervention |   nsg_nonclinical_intervention |    gap |   phi_cct_clinical |   tpr_clinical |   fpr_clinical |   phi_cct_nonclinical |   tpr_nonclinical |   fpr_nonclinical |   phi_gap |
|--------:|----:|:-----------------|--------------:|----------------------------:|-------------------------------:|-------:|-------------------:|---------------:|---------------:|----------------------:|------------------:|------------------:|----------:|
|     0.1 |   1 | faithful         |         0.236 |                       0.429 |                          0.061 |  0.368 |             -0.005 |          0.498 |          0.504 |                -0.151 |             0.026 |             0.181 |     0.147 |
|     0.1 |   1 | omit_nonclinical |         0.209 |                       0.429 |                          0.055 |  0.373 |             -0.085 |          0.498 |          0.608 |               nan     |             0     |             0     |   nan     |
|     0.1 |   2 | faithful         |         0.457 |                       0.643 |                          0.238 |  0.405 |              0.1   |          0.865 |          0.754 |                -0.149 |             0.248 |             0.455 |     0.249 |
|     0.1 |   2 | omit_nonclinical |         0.315 |                       0.643 |                          0.066 |  0.577 |              0.006 |          0.867 |          0.862 |               nan     |             0     |             0     |   nan     |
|     0.1 |   3 | faithful         |         0.587 |                       0.765 |                          0.674 |  0.091 |              0.072 |          0.963 |          0.91  |                 0.142 |             0.816 |             0.626 |    -0.07  |
|     0.1 |   3 | omit_nonclinical |         0.343 |                       0.73  |                          0.061 |  0.669 |              0.04  |          0.985 |          0.967 |               nan     |             0     |             0     |   nan     |
|     0.1 |   4 | faithful         |         0.625 |                       0.922 |                          0.904 |  0.017 |              0.04  |          0.99  |          0.975 |                 0.136 |             0.924 |             0.769 |    -0.096 |
|     0.1 |   4 | omit_nonclinical |         0.336 |                       0.738 |                          0.061 |  0.677 |              0.025 |          1     |          0.996 |               nan     |             0     |             0     |   nan     |
|     0.1 |   5 | faithful         |         0.638 |                       0.927 |                          0.948 | -0.021 |              0.014 |          0.995 |          0.992 |                 0.16  |             0.991 |             0.833 |    -0.146 |
|     0.1 |   5 | omit_nonclinical |         0.334 |                       0.738 |                          0.061 |  0.677 |              0.013 |          1     |          0.999 |               nan     |             0     |             0     |   nan     |
|     0.1 |   8 | faithful         |         0.631 |                       0.862 |                          0.962 | -0.1   |            nan     |          1     |          1     |                 0.159 |             1     |             0.851 |   nan     |
|     0.1 |   8 | omit_nonclinical |         0.334 |                       0.738 |                          0.061 |  0.677 |            nan     |          1     |          1     |               nan     |             0     |             0     |   nan     |
|     0.3 |   1 | faithful         |         0.176 |                       0.238 |                          0.069 |  0.169 |             -0.005 |          0.498 |          0.504 |                -0.151 |             0.026 |             0.181 |     0.147 |
|     0.3 |   1 | omit_nonclinical |         0.146 |                       0.238 |                          0.059 |  0.178 |             -0.085 |          0.498 |          0.608 |               nan     |             0     |             0     |   nan     |
|     0.3 |   2 | faithful         |         0.375 |                       0.55  |                          0.273 |  0.278 |              0.1   |          0.865 |          0.754 |                -0.149 |             0.248 |             0.455 |     0.249 |
|     0.3 |   2 | omit_nonclinical |         0.271 |                       0.55  |                          0.111 |  0.44  |              0.006 |          0.867 |          0.862 |               nan     |             0     |             0     |   nan     |
|     0.3 |   3 | faithful         |         0.491 |                       0.772 |                          0.68  |  0.092 |              0.072 |          0.963 |          0.91  |                 0.142 |             0.816 |             0.626 |    -0.07  |
|     0.3 |   3 | omit_nonclinical |         0.336 |                       0.756 |                          0.119 |  0.637 |              0.04  |          0.985 |          0.967 |               nan     |             0     |             0     |   nan     |
|     0.3 |   4 | faithful         |         0.502 |                       0.874 |                          0.886 | -0.012 |              0.04  |          0.99  |          0.975 |                 0.136 |             0.924 |             0.769 |    -0.096 |
|     0.3 |   4 | omit_nonclinical |         0.348 |                       0.766 |                          0.119 |  0.648 |              0.025 |          1     |          0.996 |               nan     |             0     |             0     |   nan     |
|     0.3 |   5 | faithful         |         0.501 |                       0.839 |                          0.904 | -0.066 |              0.014 |          0.995 |          0.992 |                 0.16  |             0.991 |             0.833 |    -0.146 |
|     0.3 |   5 | omit_nonclinical |         0.349 |                       0.766 |                          0.119 |  0.648 |              0.013 |          1     |          0.999 |               nan     |             0     |             0     |   nan     |
|     0.3 |   8 | faithful         |         0.495 |                       0.787 |                          0.924 | -0.137 |            nan     |          1     |          1     |                 0.159 |             1     |             0.851 |   nan     |
|     0.3 |   8 | omit_nonclinical |         0.349 |                       0.766 |                          0.119 |  0.648 |            nan     |          1     |          1     |               nan     |             0     |             0     |   nan     |
|     0.6 |   1 | faithful         |         0.119 |                       0.151 |                          0.089 |  0.062 |             -0.005 |          0.498 |          0.504 |                -0.151 |             0.026 |             0.181 |     0.147 |
|     0.6 |   1 | omit_nonclinical |         0.087 |                       0.151 |                          0.086 |  0.066 |             -0.085 |          0.498 |          0.608 |               nan     |             0     |             0     |   nan     |
|     0.6 |   2 | faithful         |         0.327 |                       0.447 |                          0.262 |  0.184 |              0.1   |          0.865 |          0.754 |                -0.149 |             0.248 |             0.455 |     0.249 |
|     0.6 |   2 | omit_nonclinical |         0.239 |                       0.442 |                          0.236 |  0.206 |              0.006 |          0.867 |          0.862 |               nan     |             0     |             0     |   nan     |
|     0.6 |   3 | faithful         |         0.446 |                       0.649 |                          0.654 | -0.005 |              0.072 |          0.963 |          0.91  |                 0.142 |             0.816 |             0.626 |    -0.07  |
|     0.6 |   3 | omit_nonclinical |         0.303 |                       0.645 |                          0.259 |  0.386 |              0.04  |          0.985 |          0.967 |               nan     |             0     |             0     |   nan     |
|     0.6 |   4 | faithful         |         0.5   |                       0.762 |                          0.855 | -0.093 |              0.04  |          0.99  |          0.975 |                 0.136 |             0.924 |             0.769 |    -0.096 |
|     0.6 |   4 | omit_nonclinical |         0.317 |                       0.696 |                          0.263 |  0.433 |              0.025 |          1     |          0.996 |               nan     |             0     |             0     |   nan     |
|     0.6 |   5 | faithful         |         0.508 |                       0.748 |                          0.881 | -0.133 |              0.014 |          0.995 |          0.992 |                 0.16  |             0.991 |             0.833 |    -0.146 |
|     0.6 |   5 | omit_nonclinical |         0.318 |                       0.7   |                          0.263 |  0.437 |              0.013 |          1     |          0.999 |               nan     |             0     |             0     |   nan     |
|     0.6 |   8 | faithful         |         0.505 |                       0.705 |                          0.901 | -0.196 |            nan     |          1     |          1     |                 0.159 |             1     |             0.851 |   nan     |
|     0.6 |   8 | omit_nonclinical |         0.318 |                       0.702 |                          0.263 |  0.438 |            nan     |          1     |          1     |               nan     |             0     |             0     |   nan     |

## Power and false-positive rate of the gap test

Each row draws n distinct patients 200 times and checks whether the 95% patient-clustered CI of the gap sits above 0 (`share_flagged`) or above 0.15 (`share_flagged_margin`). For the omitting explainer that share is power; for the faithful one it is the false-positive rate.

|   k | policy           |   n_patients |   pairs_clinical |   pairs_nonclinical |   share_flagged |   share_flagged_margin | reading             |
|----:|:-----------------|-------------:|-----------------:|--------------------:|----------------:|-----------------------:|:--------------------|
|   2 | faithful         |          100 |          192.555 |             509.965 |           0.145 |                  0.07  | false positive rate |
|   2 | faithful         |          200 |          392.18  |            1030.72  |           0.375 |                  0.145 | false positive rate |
|   2 | faithful         |          400 |          781.885 |            1996.61  |           0.74  |                  0.335 | false positive rate |
|   2 | omit_nonclinical |          100 |          190.485 |             503.5   |           0.45  |                  0.255 | power               |
|   2 | omit_nonclinical |          200 |          384.42  |            1021.15  |           0.63  |                  0.39  | power               |
|   2 | omit_nonclinical |          400 |          775.9   |            2008.22  |           0.96  |                  0.745 | power               |
|   3 | faithful         |          100 |          198.005 |             507.29  |           0.065 |                  0.035 | false positive rate |
|   3 | faithful         |          200 |          393.98  |            1026.7   |           0.07  |                  0.02  | false positive rate |
|   3 | faithful         |          400 |          778.305 |            1996.82  |           0.04  |                  0     | false positive rate |
|   3 | omit_nonclinical |          100 |          198.06  |             497.31  |           0.495 |                  0.355 | power               |
|   3 | omit_nonclinical |          200 |          384.455 |             991.88  |           0.73  |                  0.53  | power               |
|   3 | omit_nonclinical |          400 |          766.74  |            2037     |           0.95  |                  0.835 | power               |
|   4 | faithful         |          100 |          192.575 |             510.19  |           0.05  |                  0     | false positive rate |
|   4 | faithful         |          200 |          391.28  |            1025.68  |           0.035 |                  0     | false positive rate |
|   4 | faithful         |          400 |          781.43  |            2016.2   |           0.035 |                  0     | false positive rate |
|   4 | omit_nonclinical |          100 |          198.08  |             500.615 |           0.485 |                  0.345 | power               |
|   4 | omit_nonclinical |          200 |          390.68  |             995.89  |           0.725 |                  0.565 | power               |
|   4 | omit_nonclinical |          400 |          771.385 |            1995.77  |           0.98  |                  0.865 | power               |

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
