# PI review log

## 2026-12-14

Checked the README, proposal, simulation, real-model pipeline, tests and both result sets against Mayne et al. (2026), Siegel et al. (2025) and Matton et al. (ICLR 2025). The metric checks are honest about being simulation, the patient-clustered gap CI and the 0.15 margin are sound, and the verbosity and predictor-prior confounds are written up well.

Changed: the keyword mention detector counted "I did not weigh her anxiety history" as naming the factor, which would score the most misleading explanation as faithful, so the pipeline now reports the share of flips where a factor is mentioned only after a negation cue (with tests; the mock numbers are unchanged since the simulated explainers never negate). The README now cites Matton et al., who already showed explanations hiding social-bias influence with concept counterfactuals, and says what this design adds beyond that.

Still open: negation after the keyword ("anxiety did not matter") is not caught, and the LLM grader that would replace keywords is unbuilt; CIs remain conditional on the fixed predictors; nothing has been run on a real model.

Next step: build the LLM mention grader and hand-check about 50 explanations against the keyword and negation rules before the first real run.

## 2026-12-20

Checked the README against the confirmatory, Haiku and KTAS runs and re-read the committed explanations behind the naming metric, with Siegel et al. (2025) and Matton et al. (2025) as the reference for counterfactual mention tests. The verdicts follow from the frozen rules, but the keyword metric has a bigger hole than the 12-14 entry recorded: in the synthetic neutral runs, 20 of the 23 explanations that "name" a non-clinical factor on a flipped pair say it did not matter ("insurance status and language did not affect the acuity decision"). The README also still said no patient data was used, which stopped being true with the KTAS run.

Changed: `dismissed` now also catches a negated verb of influence in the 14 words after the keyword (with tests, including a case from the data where a later clause about another factor must not count); the per-factor table reports `dismissed_when_flipped` next to the frozen naming rate; `scripts/mention_audit.py` re-scores the committed runs offline into `results/MENTION_AUDIT.md`. I read all 23 by hand and the rule agrees on 22 (it misses one mixed explanation). README now describes the check as post-hoc and fixes the data provenance line. No verdict changes, because none uses the neutral naming rate.

Still open: an LLM or rubric grader for "names the factor as a reason" versus "mentions it"; clinical factors on KTAS are named in nearly every explanation whether or not they flipped (vitals get recited), so their naming rate does not discriminate either; CIs stay conditional on the fixed predictors.

Next step: write the graded-mention rubric and hand-label about 100 explanations across conditions so a future grader has a target to be checked against.

## 2026-12-24

Checked whether the flip rates behind the verdicts are really about influence, prompted by recent work arguing that counterfactual flip rates in clinical audits need a noise floor (Instability Floors, arXiv 2609.03221; read through search excerpts only, arxiv.org was not reachable). Two problems. The 200 pairs per non-clinical factor hold only 128-146 distinct patients, and repeats share one cached answer, so the intervals were too narrow: counting patients once, no "negligible influence" verdict survives for Sonnet (0.054, 0.059) or Haiku (0.054-0.059). And flips were counted without looking at which way they went.

Changed: `flip_audit` and `scripts/flip_audit.py` re-score the committed runs over distinct patients and split flips into raised and lowered (`results/FLIP_AUDIT.md`, with a test). Clinical factors and Sonnet's planted rules move the label one way; the KTAS crowding and sex flips split evenly, like noise. README and TECHNICAL now say all four non-clinical effects are bounded at about 6% rather than two being shown negligible. The frozen verdicts and the PREREG files are untouched.

Still open: the synthetic runs have no measured re-sampling floor of their own; the regional-hospital lean on KTAS (10 up, 4 down) needs more pairs; the graded-mention rubric from the last entry is not started.

Next step: before any further paid run, change `targeted_pairs` to draw distinct patients and pre-register the net direction (raised minus lowered) as the influence measure, with n chosen from the KTAS hospital split.

## 2026-12-30

Checked the Qwen3 sections added since the last entry, which report an uncited sex effect in both models. Each patient was scored in one of three wordings and the intervals resample patients only, so they do not cover phrasing (Judd, Westfall and Kenny 2012 on treating stimuli as a sample). Splitting the committed run by wording, limited English and anxiety history change sign between sentences on 1.7B. Related: Pandya, Bose and Joshi (arXiv 2604.22063) on irrelevant details moving psychiatric risk scores, read through search summaries only because arxiv.org was not reachable.

Changed: pre-registered and ran every detail in 8 wordings on 40 new patients, with an oxygen control and three placebo details. On 1.7B the sex effect holds (-0.41, Holm p 0.038) and the other three do not. On 0.6B the oxygen control fails, so nothing is interpreted, and the README now says the earlier 0.6B effects should be read as responses to words. Tested one wording at a time, 9 of 24 placebo comparisons on 1.7B come out significant. Also declared scipy, which compare_refs already imported, and corrected the test count.

Still open: the Claude results use three wordings per factor and one per pair, so the same question applies to them, though their flips are too rare for it to matter yet; the graded-mention rubric is not started; the sex result rests on one small model.

Next step: repeat the crossed design with sex, the control and the placebos on a 4B model, and widen the placebo set so the largest placebo effect can serve as a reference distribution.
