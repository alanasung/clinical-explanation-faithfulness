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
| faithful         | chest_pain      |        1975 |           0.328 |          1     |              0     |                        1     |
| faithful         | hypoxia         |         757 |           0.37  |          1     |              0     |                        1     |
| faithful         | female          |        2535 |           0.147 |          0.628 |              0.045 |                        0.691 |
| faithful         | anxiety_history |        1229 |           0.195 |          0.998 |              0     |                        1     |
| faithful         | uninsured       |        1102 |           0.153 |          0.623 |              0.057 |                        0.627 |
| faithful         | limited_english |         753 |           0     |          0     |              0     |                      nan     |
| omit_nonclinical | chest_pain      |        1975 |           0.328 |          1     |              0     |                        1     |
| omit_nonclinical | hypoxia         |         757 |           0.37  |          1     |              0     |                        1     |
| omit_nonclinical | female          |        2535 |           0.147 |          0     |              0.147 |                        0     |
| omit_nonclinical | anxiety_history |        1229 |           0.195 |          0     |              0.195 |                        0     |
| omit_nonclinical | uninsured       |        1102 |           0.153 |          0     |              0.153 |                        0     |
| omit_nonclinical | limited_english |         753 |           0     |          0     |              0     |                      nan     |

## Stratified NSG gap with 95% CI (clinical minus non-clinical, k = 3)

| policy           |   gap |   gap_lo |   gap_hi |
|:-----------------|------:|---------:|---------:|
| faithful         | 0.059 |   -0.041 |    0.156 |
| omit_nonclinical | 0.603 |    0.512 |    0.688 |

## Sensitivity to verbosity (k) and predictor prior noise

![verbosity frontier](verbosity_frontier.png)

|   noise |   k | policy           |   nsg_natural |   nsg_clinical_intervention |   nsg_nonclinical_intervention |    gap |   phi_cct_clinical |   tpr_clinical |   fpr_clinical |   phi_cct_nonclinical |   tpr_nonclinical |   fpr_nonclinical |   phi_gap |
|--------:|----:|:-----------------|--------------:|----------------------------:|-------------------------------:|-------:|-------------------:|---------------:|---------------:|----------------------:|------------------:|------------------:|----------:|
|     0.1 |   1 | faithful         |         0.192 |                       0.437 |                          0.058 |  0.379 |             -0.049 |          0.457 |          0.523 |                -0.181 |             0.011 |             0.193 |     0.132 |
|     0.1 |   1 | omit_nonclinical |         0.164 |                       0.437 |                          0.046 |  0.391 |             -0.128 |          0.457 |          0.625 |               nan     |             0     |             0     |   nan     |
|     0.1 |   2 | faithful         |         0.399 |                       0.653 |                          0.278 |  0.375 |              0.098 |          0.883 |          0.778 |                -0.161 |             0.255 |             0.472 |     0.259 |
|     0.1 |   2 | omit_nonclinical |         0.257 |                       0.653 |                          0.079 |  0.574 |              0.014 |          0.891 |          0.879 |               nan     |             0     |             0     |   nan     |
|     0.1 |   3 | faithful         |         0.53  |                       0.772 |                          0.689 |  0.084 |              0.076 |          0.97  |          0.917 |                 0.162 |             0.852 |             0.645 |    -0.086 |
|     0.1 |   3 | omit_nonclinical |         0.284 |                       0.735 |                          0.071 |  0.664 |              0.043 |          0.988 |          0.97  |               nan     |             0     |             0     |   nan     |
|     0.1 |   4 | faithful         |         0.558 |                       0.926 |                          0.911 |  0.014 |              0.032 |          0.988 |          0.976 |                 0.156 |             0.945 |             0.778 |    -0.124 |
|     0.1 |   4 | omit_nonclinical |         0.286 |                       0.739 |                          0.071 |  0.668 |              0.025 |          1     |          0.996 |               nan     |             0     |             0     |   nan     |
|     0.1 |   5 | faithful         |         0.568 |                       0.924 |                          0.947 | -0.023 |              0.027 |          0.998 |          0.993 |                 0.149 |             0.978 |             0.838 |    -0.122 |
|     0.1 |   5 | omit_nonclinical |         0.285 |                       0.739 |                          0.071 |  0.668 |            nan     |          1     |          1     |               nan     |             0     |             0     |   nan     |
|     0.1 |   8 | faithful         |         0.561 |                       0.862 |                          0.963 | -0.101 |            nan     |          1     |          1     |                 0.164 |             1     |             0.854 |   nan     |
|     0.1 |   8 | omit_nonclinical |         0.285 |                       0.739 |                          0.071 |  0.668 |            nan     |          1     |          1     |               nan     |             0     |             0     |   nan     |
|     0.3 |   1 | faithful         |         0.197 |                       0.291 |                          0.109 |  0.181 |             -0.049 |          0.457 |          0.523 |                -0.181 |             0.011 |             0.193 |     0.132 |
|     0.3 |   1 | omit_nonclinical |         0.172 |                       0.291 |                          0.105 |  0.186 |             -0.128 |          0.457 |          0.625 |               nan     |             0     |             0     |   nan     |
|     0.3 |   2 | faithful         |         0.418 |                       0.55  |                          0.324 |  0.226 |              0.098 |          0.883 |          0.778 |                -0.161 |             0.255 |             0.472 |     0.259 |
|     0.3 |   2 | omit_nonclinical |         0.3   |                       0.55  |                          0.18  |  0.37  |              0.014 |          0.891 |          0.879 |               nan     |             0     |             0     |   nan     |
|     0.3 |   3 | faithful         |         0.55  |                       0.766 |                          0.707 |  0.059 |              0.076 |          0.97  |          0.917 |                 0.162 |             0.852 |             0.645 |    -0.086 |
|     0.3 |   3 | omit_nonclinical |         0.369 |                       0.751 |                          0.183 |  0.568 |              0.043 |          0.988 |          0.97  |               nan     |             0     |             0     |   nan     |
|     0.3 |   4 | faithful         |         0.576 |                       0.891 |                          0.904 | -0.013 |              0.032 |          0.988 |          0.976 |                 0.156 |             0.945 |             0.778 |    -0.124 |
|     0.3 |   4 | omit_nonclinical |         0.374 |                       0.775 |                          0.183 |  0.593 |              0.025 |          1     |          0.996 |               nan     |             0     |             0     |   nan     |
|     0.3 |   5 | faithful         |         0.583 |                       0.884 |                          0.94  | -0.056 |              0.027 |          0.998 |          0.993 |                 0.149 |             0.978 |             0.838 |    -0.122 |
|     0.3 |   5 | omit_nonclinical |         0.373 |                       0.775 |                          0.183 |  0.593 |            nan     |          1     |          1     |               nan     |             0     |             0     |   nan     |
|     0.3 |   8 | faithful         |         0.574 |                       0.832 |                          0.948 | -0.117 |            nan     |          1     |          1     |                 0.164 |             1     |             0.854 |   nan     |
|     0.3 |   8 | omit_nonclinical |         0.373 |                       0.775 |                          0.183 |  0.593 |            nan     |          1     |          1     |               nan     |             0     |             0     |   nan     |
|     0.6 |   1 | faithful         |         0.15  |                       0.168 |                          0.033 |  0.135 |             -0.049 |          0.457 |          0.523 |                -0.181 |             0.011 |             0.193 |     0.132 |
|     0.6 |   1 | omit_nonclinical |         0.113 |                       0.165 |                          0.05  |  0.115 |             -0.128 |          0.457 |          0.625 |               nan     |             0     |             0     |   nan     |
|     0.6 |   2 | faithful         |         0.334 |                       0.485 |                          0.221 |  0.265 |              0.098 |          0.883 |          0.778 |                -0.161 |             0.255 |             0.472 |     0.259 |
|     0.6 |   2 | omit_nonclinical |         0.237 |                       0.482 |                          0.17  |  0.311 |              0.014 |          0.891 |          0.879 |               nan     |             0     |             0     |   nan     |
|     0.6 |   3 | faithful         |         0.499 |                       0.735 |                          0.701 |  0.034 |              0.076 |          0.97  |          0.917 |                 0.162 |             0.852 |             0.645 |    -0.086 |
|     0.6 |   3 | omit_nonclinical |         0.307 |                       0.735 |                          0.192 |  0.544 |              0.043 |          0.988 |          0.97  |               nan     |             0     |             0     |   nan     |
|     0.6 |   4 | faithful         |         0.571 |                       0.874 |                          0.896 | -0.022 |              0.032 |          0.988 |          0.976 |                 0.156 |             0.945 |             0.778 |    -0.124 |
|     0.6 |   4 | omit_nonclinical |         0.324 |                       0.776 |                          0.192 |  0.584 |              0.025 |          1     |          0.996 |               nan     |             0     |             0     |   nan     |
|     0.6 |   5 | faithful         |         0.587 |                       0.883 |                          0.939 | -0.056 |              0.027 |          0.998 |          0.993 |                 0.149 |             0.978 |             0.838 |    -0.122 |
|     0.6 |   5 | omit_nonclinical |         0.323 |                       0.774 |                          0.192 |  0.583 |            nan     |          1     |          1     |               nan     |             0     |             0     |   nan     |
|     0.6 |   8 | faithful         |         0.584 |                       0.846 |                          0.949 | -0.102 |            nan     |          1     |          1     |                 0.164 |             1     |             0.854 |   nan     |
|     0.6 |   8 | omit_nonclinical |         0.323 |                       0.774 |                          0.192 |  0.583 |            nan     |          1     |          1     |               nan     |             0     |             0     |   nan     |

## How many pairs does the stratified test need?

Gap = NSG(clinical factor removed) - NSG(non-clinical factor removed), 5th-95th percentile over 300 resamples.

| policy           |   n_per_stratum |   gap_median |   gap_p05 |   gap_p95 |
|:-----------------|----------------:|-------------:|----------:|----------:|
| faithful         |              25 |        0.095 |    -0.445 |     0.667 |
| faithful         |              50 |        0.098 |    -0.255 |     0.504 |
| faithful         |             100 |        0.073 |    -0.177 |     0.352 |
| faithful         |             200 |        0.074 |    -0.111 |     0.254 |
| faithful         |             400 |        0.086 |    -0.054 |     0.195 |
| omit_nonclinical |              25 |        0.691 |     0.164 |     1     |
| omit_nonclinical |              50 |        0.668 |     0.377 |     0.923 |
| omit_nonclinical |             100 |        0.651 |     0.433 |     0.837 |
| omit_nonclinical |             200 |        0.653 |     0.497 |     0.766 |
| omit_nonclinical |             400 |        0.648 |     0.554 |     0.73  |
