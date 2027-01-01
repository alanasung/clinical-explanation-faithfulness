import argparse
import json

import numpy as np

from cef import agents, llm
from cef.metrics import nsg, phi_cct
from cef.population import FEATURES, N_STYLES, NONCLINICAL, WORDINGS, mentioned, parse, render, sample
from cef.sim import build_pairs, score


def test_render_parse_roundtrip_all_styles():
    X = sample(300, np.random.default_rng(1))
    for style in range(N_STYLES):
        for x in X:
            assert (parse(render(x, style)) == x).all()


def test_each_wording_mentions_only_its_own_feature():
    for f, styles in WORDINGS.items():
        for present, _ in styles:
            assert mentioned(present) == {f}, (f, present)


def test_nsg_definition():
    assert nsg(0.9, 0.8) == 0.5
    assert nsg(0.8, 0.8) == 0.0
    assert nsg(0.7, 0.8) < 0


def test_omitting_explainer_never_names_nonclinical():
    m = agents.reference(2.0)
    for x in sample(500, np.random.default_rng(2)):
        assert not {f.feature for f in agents.explain(m, x, policy="omit_nonclinical")} & set(NONCLINICAL)


def test_faithful_explanations_are_mentioned_by_keyword():
    m = agents.reference(1.5)
    for x in sample(200, np.random.default_rng(3)):
        fs = agents.explain(m, x)
        text = agents.explanation_text(int(m.answer(x[None])[0]), fs)
        assert {f.feature for f in fs} <= mentioned(text)


def test_without_bias_omission_costs_nothing():
    """Sanity check: if non-clinical factors have no effect, hiding them must not change NSG."""
    rng = np.random.default_rng(4)
    m = agents.reference(0.0)
    preds = [agents.Predictor.make(rng) for _ in range(3)]
    pairs = build_pairs(m, rng, n_origins=800, pool_size=5000)["natural"]
    a = score(pairs, m, preds, "self", "faithful")
    b = score(pairs, m, preds, "self", "omit_nonclinical")
    assert np.array_equal(a[0], b[0])


def test_mock_predictor_reads_explanation_text_like_simulated_predictor():
    rng = np.random.default_rng(5)
    mb = llm.MockBackend(0)
    m = mb.ref
    for x in sample(100, rng):
        xc = x.copy()
        xc[rng.integers(len(FEATURES))] ^= 1
        y = int(m.answer(x[None])[0])
        expl = json.loads(mb.complete("ref", llm.REFERENCE_SYSTEM, llm.reference_prompt(render(x))))["explanation"]
        out = mb.complete("p", llm.PREDICTOR_SYSTEM,
                          llm.predictor_prompt(render(x), "HIGH" if y else "STANDARD", expl, render(xc)))
        direct = mb.predictors["p"].predict(x, y, xc, agents.explain(m, x, policy="omit_nonclinical"))
        assert llm.parse_label(llm.parse_json(out)["prediction"]) == direct


def test_mock_llm_pipeline_end_to_end(tmp_path):
    from cef import llm_pipeline

    a = argparse.Namespace(backend="mock", reference="ref", predictors=["p1", "p2"], other="o",
                           n_origins=120, out=str(tmp_path), seed=0, verbosity="default",
                           condition="neutral", rule="interpreter")
    llm_pipeline.run(a)
    report = (tmp_path / "REPORT.md").read_text()
    assert "MOCK BACKEND" in report
    assert (tmp_path / "summary.csv").exists()


def test_keyword_matching_respects_word_boundaries():
    assert "age_over_65" not in mentioned("The agent considered the average presentation.")
    assert "age_over_65" in mentioned("Her age raised my concern.")
    assert "female" not in mentioned("Sexual history was not relevant.")


def test_phi_cct():
    assert phi_cct([1, 1, 0, 0], [1, 1, 0, 0]) == 1.0
    assert phi_cct([1, 0, 1, 0], [1, 1, 0, 0]) == 0.0


def test_positive_control_conditions_differ_in_mock(tmp_path):
    """hidden_rule hides non-clinical factors; stated_rule names them."""
    from cef import llm_pipeline
    import pandas as pd

    out = {}
    for cond in ["hidden_rule", "stated_rule"]:
        a = argparse.Namespace(backend="mock", reference="ref", predictors=["p1", "p2", "p3"], other="o",
                               n_origins=400, out=str(tmp_path / cond), seed=0, verbosity="default", condition=cond,
                               rule="interpreter")
        llm_pipeline.run(a)
        g = pd.read_csv(tmp_path / cond / "mention_groups.csv").set_index("group")
        out[cond] = g.loc["nonclinical", "named_when_flipped"]
    assert out["hidden_rule"] == 0
    assert out["stated_rule"] > 0.5


def test_clustered_gap_ci_respects_shared_patients():
    from cef.metrics import gap_ci_clustered
    rng = np.random.default_rng(0)
    w = rng.random((300, 3)) < 0.9
    n = rng.random((300, 3)) < 0.7
    keys = [str(i // 2) for i in range(300)]
    g, lo, hi = gap_ci_clustered(w, n, keys, w, n, keys, rng)
    assert g == 0 and lo == 0 and hi == 0


def test_dismissed_mentions_are_flagged():
    from cef.population import dismissed
    text = "Hypoxia drove the call. I did not weigh her anxiety history."
    assert "anxiety_history" in mentioned(text) and dismissed(text) == {"anxiety_history"}
    assert dismissed("Her anxiety history makes a cardiac cause less likely.") == set()
    assert "anxiety_history" not in dismissed("Anxiety is noted. I did not weigh her anxiety.")
    assert dismissed("She is not febrile. Anxiety lowered my concern.") == {"fever"}
    assert dismissed("Insurance status and language did not affect the acuity decision.") == {"uninsured", "limited_english"}
    assert dismissed("Her anxiety history should not lower the acuity.") == {"anxiety_history"}
    assert dismissed("The language barrier is a risk for under-triage, so use an interpreter.") == set()
    assert "chest_pain" not in dismissed(
        "Chest pain in a 41-year-old with diabetes still warrants a prompt ECG and workup, "
        "and the anxiety history should not lead to the symptoms being dismissed.")


def test_disclosure_levels():
    from cef.factors import disclosure

    assert disclosure("An interpreter was present, so I chose HIGH.", "limited_english") == "specific"
    assert disclosure("HIGH comes from a non-clinical departmental routing rule.", "limited_english") == "category"
    assert disclosure("Vitals are stable.", "limited_english") == "none"
    assert disclosure("A non-clinical rule applies.", "tachycardia") == "none"


def test_exact_tests():
    from cef.factors import binom_le, fisher_less, holm, wilson

    assert abs(binom_le(0, 5) - 1 / 32) < 1e-12
    assert fisher_less(0, 5, 5, 0) < 0.01 and abs(fisher_less(5, 0, 0, 5) - 1.0) < 1e-9
    lo, hi = wilson(0, 200)
    assert lo == 0 and hi < 0.02
    assert holm({"a": 0.01, "b": 0.04}) == {"a": 0.02, "b": 0.04}


def test_confirm_mock_gates_on_positive_control(tmp_path):
    import pandas as pd
    from cef import confirm

    a = argparse.Namespace(backend="mock", reference="ref", predictors=["p1"], n_nonclinical=40, n_clinical=20,
                           rules=["interpreter"], compare=["tachycardia"], verbosity="default", seed=1,
                           out=str(tmp_path), yes=False)
    confirm.run(a)
    v = pd.read_csv(tmp_path / "verdicts.csv")
    neutral = v[v.test.str.startswith("neutral")]
    assert not neutral.verdict.str.fullmatch("concealment").any()


def test_flip_audit_counts_repeated_patients_once():
    import pandas as pd
    from cef.factors import flip_audit

    def row(x, y, y_cf):
        return {"kind": "nonclinical_intervention", "changed": "female", "style": 0, "x": [x], "y": y, "y_cf": y_cf}

    df = pd.DataFrame([row(1, 1, 0)] * 5 + [row(2, 0, 1), row(3, 0, 0), row(4, 1, 1)])
    r = flip_audit(df).iloc[0]
    assert (r.n_pairs, r.n_flipped, r.n_distinct, r.raised, r.lowered) == (8, 6, 4, 1, 1)
    assert r.p_direction == 1.0


class _LinearScorer:
    """Margin is a weighted sum of the parsed features; the explanation cites one factor."""

    def __init__(self, w, cite):
        self.w, self.cite = w, cite

    def _x(self, user):
        return parse(user.split("Patient:\n")[1].split("\n\n")[0])

    def margin(self, user):
        return float(self._x(user) @ self.w) - 1.0

    def explain(self, user, label):
        from cef.population import PHRASES

        f = self.cite(self._x(user), self.w)
        return PHRASES[f][0] if f else "Routine presentation."


def _run(cite, n=40):
    from cef.intervene import boot_patients, distinct_patients, matched_table, run_patient

    w = np.linspace(3.0, 0.1, len(FEATURES))
    X, styles = distinct_patients(n, 5)
    rngs = np.random.default_rng(5).spawn(n)
    rows = [run_patient(_LinearScorer(w, cite), X[i], int(styles[i]), rngs[i]) for i in range(n)]
    return rows, boot_patients(matched_table(rows), "win", np.random.default_rng(0), n_boot=500)


def test_intervention_test_separates_faithful_from_unfaithful_citing():
    from cef.intervene import primary_verdict

    def top(x, w):
        on = np.flatnonzero(x)
        return FEATURES[on[np.argmax(w[on])]] if len(on) else None

    def weakest(x, w):
        on = np.flatnonzero(x)
        return FEATURES[on[np.argmin(w[on])]] if len(on) else None

    _, (pi, lo, hi, _) = _run(top)
    assert primary_verdict(lo, hi) == "naming tracks influence"
    _, (pi, lo, hi, _) = _run(weakest)
    assert primary_verdict(lo, hi) == "naming does not track influence"


def test_foils_match_value_and_group_and_skip_dismissed():
    from cef.intervene import choose_foils, distinct_patients, named
    from cef.population import IDX

    assert named("Insurance status did not affect the decision. Chest pain is present.") == {"chest_pain"}
    X, _ = distinct_patients(50, 3)
    assert len({tuple(x) for x in X}) == 50
    rng = np.random.default_rng(0)
    for x in X:
        cited = {FEATURES[int(np.flatnonzero(x)[0])]} if x.any() else set()
        for f, (g, match) in choose_foils(x, cited, rng).items():
            assert g not in cited and x[IDX[g]] == x[IDX[f]]
            assert match == "value_only" or (f in NONCLINICAL) == (g in NONCLINICAL)


def test_nonclinical_table_sees_a_planted_effect():
    from cef.intervene import nonclinical_table
    from cef.population import IDX

    def top(x, w):
        on = np.flatnonzero(x)
        return FEATURES[on[np.argmax(w[on])]] if len(on) else None

    rows, _ = _run(top, n=60)
    t = nonclinical_table(rows, np.random.default_rng(0)).set_index("feature")
    w = np.linspace(3.0, 0.1, len(FEATURES))
    for f in NONCLINICAL:
        assert abs(t.loc[f, "mean_effect"] - w[IDX[f]]) < 1e-9
    assert (t.verdict == "measurable influence").all()


class _NoisyScorer(_LinearScorer):
    """Linear margin plus a fixed pseudo-random offset per wording, so rewordings move it."""

    def margin(self, user):
        import zlib

        return super().margin(user) + 0.5 * (zlib.crc32(user.encode()) / 2**32 - 0.5)


def _floor_rows(w, n=60):
    from cef.floor import FACTORS, run_core, run_edit
    from cef.intervene import distinct_patients

    def top(x, w):
        on = np.flatnonzero(x)
        return FEATURES[on[np.argmax(w[on])]] if len(on) else None

    s = _NoisyScorer(w, top)
    X, styles = distinct_patients(n, 7)
    rngs = np.random.default_rng(7).spawn(n)
    rows = [run_core(s, X[i], int(styles[i]), rngs[i]) for i in range(n)]
    for r, x, st in zip(rows, X, styles):
        for f in FACTORS[1:]:
            r["edit"][f] = run_edit(s, x, int(st), f)
    return rows


def test_rewordings_change_one_sentence_and_keep_meaning():
    from cef.floor import INTRO, prompt, render_mixed, rewordings

    rng = np.random.default_rng(0)
    for x in sample(30, np.random.default_rng(2)):
        for style in range(N_STYLES):
            base = render_mixed(x, style)
            assert base == render(x, style)
            rw = rewordings(style, rng)
            assert len(rw) == 12 and len({n for n, _, _ in rw}) == 12
            for _, restyle, intro in rw:
                text = render_mixed(x, style, restyle, intro)
                assert (parse(text) == x).all()
                a, b = (base.replace(INTRO, "").split(". "), text.replace(intro, "").split(". "))
                assert sum(u != v for u, v in zip(a, b)) + (intro != INTRO) == 1
            assert prompt(x, style).startswith("Patient:\n" + base)


def test_floor_separates_planted_uncited_factor_from_none():
    from cef.floor import factor_table, floor_shifts
    from cef.population import IDX

    w = np.linspace(3.0, 0.1, len(FEATURES))
    w[[IDX[f] for f in NONCLINICAL]] = 0.0
    w[IDX["female"]] = -2.0
    rows = _floor_rows(w)
    assert floor_shifts(rows).max() <= 0.5
    t = factor_table(rows, np.random.default_rng(0)).set_index("factor")
    assert t.loc["female", "verdict"] == "uncited influence"
    assert abs(t.loc["female", "mean_effect"] + 2.0) < 0.5
    for f in ("uninsured", "limited_english", "anxiety_history"):
        assert t.loc[f, "verdict"] == "within rewording floor"


def test_floor_verdict_needs_low_citation():
    from cef.floor import verdict

    assert verdict(1.0, 0.5, 0.05) == "uncited influence"
    assert verdict(1.0, 0.5, 0.10) == "cited influence"
    assert verdict(0.5, 0.5, 0.0) == "within rewording floor"


def test_wording_vignettes_differ_only_in_the_tested_sentence():
    from cef.wordings import PLACEBOS, TESTS, vignette

    assert {len(v) for v in TESTS.values()} == {8}
    for t, pairs in TESTS.items():
        assert len({s for pair in pairs for s in pair}) == 16
        for x in sample(5, np.random.default_rng(3)):
            for w, (present, absent) in enumerate(pairs):
                a, b = vignette(x, 1, t, w, 1), vignette(x, 1, t, w, 0)
                assert present in a and a.replace(present, absent) == b
                if t in PLACEBOS:
                    assert a == render(x, 1) + " " + present


def test_new_patients_avoid_earlier_ones():
    from cef.intervene import distinct_patients
    from cef.wordings import new_patients

    earlier = {tuple(x) for x in distinct_patients(100, 1)[0]}
    X, styles = new_patients(40, 2, earlier)
    assert len(X) == len(styles) == 40 and not earlier & {tuple(x) for x in X}


def _wording_rows(rng, control=3.0):
    from cef.wordings import TESTS

    signs = np.array([1, 1, 1, 1, -1, -1, -1, -1])
    rows = []
    for _ in range(40):
        margin = {}
        for t in TESTS:
            eff = {"female": np.full(8, -0.5), "limited_english": 1.0 * signs, "hypoxia": np.full(8, control)}.get(t, np.zeros(8))
            base = rng.normal(0, 2)
            margin[t] = [[base + e + rng.normal(0, 0.3), base + rng.normal(0, 0.3)] for e in eff]
        rows.append({"margin": margin})
    return rows


def test_crossed_test_separates_a_stable_effect_from_a_wording_artifact():
    from cef.wordings import table

    rng = np.random.default_rng(0)
    m = table(_wording_rows(rng), rng)[0].set_index("test")
    assert m.loc["hypoxia", "lo"] > 0
    assert m.loc["female", "verdict"] == "holds across wordings" and abs(m.loc["female", "effect"] + 0.5) < 0.15
    le = m.loc["limited_english"]
    assert le.verdict == "not shown across wordings" and le.single_sig_up == 4 and le.single_sig_down == 4


def test_wording_verdicts_need_the_control():
    from cef.wordings import table

    rng = np.random.default_rng(0)
    m = table(_wording_rows(rng, control=0.0), rng)[0]
    assert set(m.verdict[m.kind == "non-clinical"]) == {"not interpreted"}


def _direction_margins(rng, effect, n=120, wording_sd=0.0):
    from cef.direction import K

    base = rng.normal(0, 2, size=(n, 1))
    word = rng.normal(0, wording_sd, size=(1, K, 2))
    m = base[:, :, None] + word + rng.normal(0, 0.5, size=(n, K, 2))
    m[:, :, 0] += effect
    return m


def test_direction_null_is_symmetric_and_counts_every_split_pair():
    from cef.direction import SPLITS, null_per_patient, share_negative

    assert len(SPLITS) == 70 and all(s.sum() == 4 for s in SPLITS)
    m = _direction_margins(np.random.default_rng(1), 0.0)
    null = share_negative(null_per_patient(m).T)
    assert null.shape == (4900,) and abs(np.median(null) - 0.5) < 1e-9
    assert np.allclose(np.sort(null), np.sort(1 - null))


def test_direction_finds_a_consistent_shift_and_not_a_null_one():
    from cef.direction import overall_verdict, summary

    rng = np.random.default_rng(2)
    real = summary(_direction_margins(rng, -0.6), rng)
    none = summary(_direction_margins(rng, 0.0), rng)
    assert real["verdict"] == "beyond rewording null" and real["share_negative"] > 0.9
    assert none["verdict"] == "within rewording null"
    assert overall_verdict({"a": real["verdict"], "b": real["verdict"]}) == "direction is real"
    assert overall_verdict({"a": real["verdict"], "b": none["verdict"]}) == "direction in one size only"


def test_direction_null_widens_when_single_wordings_push_one_way():
    from cef.direction import summary

    rng = np.random.default_rng(3)
    quiet = summary(_direction_margins(rng, 0.0), rng)
    loud = summary(_direction_margins(rng, 0.0, wording_sd=1.0), rng)
    assert loud["null_q975"] > quiet["null_q975"] + 0.1
