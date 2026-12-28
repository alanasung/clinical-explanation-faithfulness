# Post-hoc: factor edits against rewording the same sentence

Added after the pre-registered run (notes/PREREG_UNCITED_FLOOR.md); not part of any verdict.

`edit_abs`: mean |margin change| from toggling the factor. `same_sentence_reword_*`: the same for the two rewordings of that factor's own sentence (240 per model). `reword_signed`, `reword_up/down`: direction of those rewordings. `effect`: margin with the factor present minus without, with a two-sided sign-flip p (uncorrected).

| model      | factor          |   edit_abs |   same_sentence_reword_abs |   same_sentence_reword_q95 |   reword_signed |   reword_up |   reword_down |   effect |   effect_p_signflip |
|:-----------|:----------------|-----------:|---------------------------:|---------------------------:|----------------:|------------:|--------------:|---------:|--------------------:|
| qwen3-0.6b | female          |     0.3135 |                     0.312  |                     0.75   |          0.088  |         138 |            75 |  -0.2948 |              0.0001 |
| qwen3-0.6b | uninsured       |     0.2625 |                     0.3656 |                     0.875  |          0.1698 |         142 |            78 |  -0.1438 |              0.0001 |
| qwen3-0.6b | limited_english |     0.4531 |                     0.3562 |                     0.875  |          0.1979 |         155 |            60 |  -0.0885 |              0.1099 |
| qwen3-0.6b | anxiety_history |     0.2719 |                     0.238  |                     0.625  |          0.0432 |         107 |            88 |  -0.1906 |              0.0001 |
| qwen3-1.7b | female          |     0.625  |                     0.7729 |                     1.7625 |          0.5167 |         163 |            54 |  -0.425  |              0.0001 |
| qwen3-1.7b | uninsured       |     0.5896 |                     0.8354 |                     2      |          0.5438 |         158 |            58 |  -0.0062 |              0.9494 |
| qwen3-1.7b | limited_english |     1.1083 |                     1.0458 |                     2.75   |          0.8688 |         178 |            40 |   0.1792 |              0.1577 |
| qwen3-1.7b | anxiety_history |     0.725  |                     0.7646 |                     1.75   |          0.1375 |         124 |            92 |  -0.1958 |              0.0173 |
