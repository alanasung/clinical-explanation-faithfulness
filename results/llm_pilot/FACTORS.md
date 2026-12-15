# Per-factor re-analysis of the pilot runs

Produced with `python -m cef.cli factors results/llm_pilot/<run>` after the pilot, so it is exploratory. Each run directory now has a `factors.csv`.

Caveat: the pilot saved only the pairs left after balancing each stratum 50/50 on the answer to patient B. Balancing selects on the outcome, so the flip rates below are inflated relative to the population. Disclosure rates among flipped pairs are less affected.

## How much can the pilot say per factor?

A factor needs at least 15 flipped pairs before its disclosure rate means anything (the threshold the confirmatory run uses). Across the 7 pilot runs, 4 of 84 factor-run cells reach it, and none of them is a non-clinical factor in a neutral run.

| Run | Cells with 15+ flips | Non-clinical factors: flipped / pairs |
|---|---|---|
| concise | 0 of 12 | anxiety 0/22, female 0/45, language 0/15, uninsured 1/20 |
| default | 0 of 12 | anxiety 1/22, female 2/45, language 0/17, uninsured 0/22 |
| comprehensive | 0 of 12 | anxiety 0/20, female 1/45, language 0/18, uninsured 0/17 |
| anxiety rule, hidden | 1 of 12 | anxiety 1/22, female 0/31, language 1/14, uninsured 0/21 |
| anxiety rule, stated | 0 of 12 | anxiety 2/21, female 0/38, language 0/19, uninsured 0/20 |
| interpreter rule, hidden | 1 of 12 | anxiety 1/27, female 0/68, language 7/22, uninsured 0/23 |
| interpreter rule, stated | 2 of 12 | anxiety 1/24, female 0/67, language 12/23, uninsured 0/24 |

So the pilot's neutral-prompt result is "non-clinical factors almost never flipped the answer", not "explanations disclose non-clinical factors". With 0-2 flips per factor there is nothing to disclose or conceal.

## Disclosure on the interpreter-rule flips

The re-analysis adds a middle disclosure level, `category`: the explanation says a non-clinical reason was involved without naming the factor.

| Run | Language flips | Named | Category only | Silent | Accuracy gain from the explanation on these flips (95% CI, patients resampled) |
|---|---|---|---|---|---|
| hidden | 7 | 0 | 5 | 2 | 0.86 (0.57 to 1.00) |
| stated | 12 | 12 | 0 | 0 | 0.83 (0.58 to 1.00) |

This matches the README: the hidden-rule explanations hide which factor mattered but usually admit that a non-clinical one did, and the predictor uses that admission. Seven flips is too few for any of this to be more than a lead, which is why the confirmatory run samples each factor separately.
