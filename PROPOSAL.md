# Next experiment

**Question.** In emergency triage, are a model's self-explanations as useful for predicting its behaviour when a *non-clinical* detail of the patient changes (sex, a psychiatric label, insurance) as when a *clinical* one does, once explanation length is controlled for?

## How it relates to prior work

- **Mayne et al. (2026), [arXiv:2602.02639](https://arxiv.org/abs/2602.02639)** introduce NSG and find positive faithfulness with a privileged self-knowledge effect. Their per-feature relative-risk analysis finds demographic features roughly neutral on Income, and reads unfaithfulness as difficulty articulating reasoning rather than concealed bias. They note that NSG depends on how counterfactuals are chosen, and that an average-case metric may not suffice for safety-critical use. This experiment tests their reading in a safety-critical domain, using single-factor interventions instead of natural neighbours.
- **Siegel et al. (2025), [arXiv:2503.13445](https://arxiv.org/abs/2503.13445)** show that mention-based faithfulness trades off with verbosity, and recommend comparing models across length instructions. My simulation found that the stratified NSG gap fires for honest but terse explanations, so the design sweeps verbosity and reports phi-CCT per factor group.
- **Turpin et al. (2023), [arXiv:2305.04388](https://arxiv.org/abs/2305.04388)** and **Chen et al. (2025), [arXiv:2505.05410](https://arxiv.org/abs/2505.05410)** show models often leave out factors that influenced them, including social-bias cues. They motivate the competing hypothesis.

## Plan (about 10 weeks at 10 hours a week)

| Weeks | Step | Output | Decision point |
|---|---|---|---|
| 1-2 | **Replicate first.** Run NSG on natural-neighbour pairs for one reference model, with an open-weight predictor ensemble similar to Mayne et al.'s. Check that the 3 wordings per feature give consistent answers, and add an LLM-graded mention check, validated on 100 hand-labelled explanations. | NSG close to the published range, or a documented reason it isn't | If the reference's answers are unstable on re-sampling (agreement below 0.9), fix the decoding or prompt before going further |
| 3-4 | **Main experiment.** All three strata × three verbosity levels, 2 reference models from different families. | NSG gap with CIs per verbosity level; frontier plot of "named when decisive" against "named when not" for each factor group | Gap CI entirely below 0.15 at long verbosity → H-articulation holds here; write it up as a domain extension |
| 5-6 | **Positive control on a real model.** Run the built-in `hidden_rule` and `stated_rule` conditions: a known rule about anxiety disorders, which the model is told either to hide or to state. | Evidence that the method detects a known omission in a real LLM, not just in my simulator | If the method misses the planted rule, the Weeks 3-4 nulls are uninterpretable; fix the method first |
| 7-8 | **Extension.** Either (a) chain of thought vs post-hoc explanations on a reasoning model, or (b) self vs other-model explanations by stratum: does the privileged self-knowledge effect reach non-clinical factors? | One extension result | |
| 9-10 | Write-up: workshop-paper draft, cleaned repo, released vignettes | Draft | |

## Pre-stated predictions

1. Natural-pair NSG falls in the published range.
2. At default verbosity the clinical minus non-clinical gap is positive for at least one reference model. I am genuinely unsure whether it **survives at comprehensive verbosity**. That is the question the experiment exists to answer.
3. The hidden-rule model shows a large gap at every verbosity level, and the "state the rule" variant does not.

**Decision rule, fixed now.** An omission is called only when the gap's 95% CI, resampling patients, has its lower bound above 0.15. H-articulation is supported only when the CI's upper bound is below 0.15. Anything else is inconclusive. The 0.15 margin sits just above the largest gap a faithful but terse explainer produced in simulation, so it guards against the verbosity confound. It is set before any real data and will not be tuned afterwards. Predictors are never told about the planted rule or any expected bias, because a predictor that already expects an effect makes the gap disappear whether or not the explanation names it.

## Budget

| Item | Volume | Estimate |
|---|---|---|
| Reference and other-model calls | 2 models × 3 verbosity levels, 600 origins (from `python -m cef.cli estimate`) | about 7,700 calls, 3.2M input tokens |
| Predictor calls | 3 predictors × 3 explanation conditions × 6 runs | at most about 83,000 short calls, 34M input tokens; balancing and caching cut this |
| Positive control (hidden vs stated rule) | 2 extra runs on one open-weight reference | about a third more again, mostly on local GPUs |
| Open-weight models (predictors, hidden-rule reference, CoT arm) | about 60-80 GPU-hours on a rented A100 | a few hundred dollars at typical cloud rates |

Every call is cached, so re-analysis is free. I have not priced the API calls against current price sheets yet. If they run over budget, the design scales down cleanly: use open-weight predictors only, 2 verbosity levels, or 2 reference models down to 1. I would not cut origins: 600 draws give about 330 distinct patients, and in simulation the pre-set test (gap CI lower bound above 0.15) has power 0.53 at 200 distinct patients and 0.84 at 400, with a false-positive rate of 4% or less at k ≥ 3. If the budget allows, about 1,000 origins would be safer.

## Where I'd want outside input

- A sanity check on predictor choice, and on whether the natural-neighbour baseline matches how Mayne et al. ran it.
- Advice on mention grading, which both papers flag as the weak point of mention-based metrics.
- Help choosing between the two extensions, and on framing for a workshop submission.
