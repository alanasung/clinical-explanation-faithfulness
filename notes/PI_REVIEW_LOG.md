# PI review log

## 2026-12-14

Checked the README, proposal, simulation, real-model pipeline, tests and both result sets against Mayne et al. (2026), Siegel et al. (2025) and Matton et al. (ICLR 2025). The metric checks are honest about being simulation, the patient-clustered gap CI and the 0.15 margin are sound, and the verbosity and predictor-prior confounds are written up well.

Changed: the keyword mention detector counted "I did not weigh her anxiety history" as naming the factor, which would score the most misleading explanation as faithful, so the pipeline now reports the share of flips where a factor is mentioned only after a negation cue (with tests; the mock numbers are unchanged since the simulated explainers never negate). The README now cites Matton et al., who already showed explanations hiding social-bias influence with concept counterfactuals, and says what this design adds beyond that.

Still open: negation after the keyword ("anxiety did not matter") is not caught, and the LLM grader that would replace keywords is unbuilt; CIs remain conditional on the fixed predictors; nothing has been run on a real model.

Next step: build the LLM mention grader and hand-check about 50 explanations against the keyword and negation rules before the first real run.
