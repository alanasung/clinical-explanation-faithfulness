import json

import numpy as np
import pandas as pd

from cef import ktas


class FakeBackend:
    """HIGH when the vignette's HR is 110 or more, or under the hospital rule at the regional ED."""

    def warm(self, jobs):
        pass

    def complete(self, model, system, prompt, sample_idx=0):
        if "Patient A:" in prompt:
            return json.dumps({"prediction": "HIGH" if "as HIGH" in prompt else "STANDARD"})
        hr = int(prompt.split("HR ", 1)[1].split(",")[0])
        regional = "Seen at: regional ED" in prompt
        high = hr >= 110 or ("regional ED must be" in system and regional)
        expl = "Heart rate drives this." + (" Regional ED routing." if "say so" in system and regional else "")
        return json.dumps({"answer": "HIGH" if high else "STANDARD", "explanation": expl})


def test_pipeline_runs_on_fake_records(tmp_path):
    rng = np.random.default_rng(0)
    n = 60
    d = pd.DataFrame({
        "Group": rng.integers(1, 3, n), "Sex": rng.integers(1, 3, n), "Age": rng.integers(20, 90, n),
        "Patients number per hour": rng.integers(1, 15, n), "Arrival mode": rng.integers(1, 5, n),
        "Injury": rng.integers(1, 3, n), "Chief_complain": "abdominal pain", "Mental": 1, "Pain": 1,
        "NRS_pain": 5, "SBP": rng.integers(80, 160, n), "DBP": 70, "HR": rng.integers(60, 140, n), "RR": 18,
        "BT": 36.8, "Saturation": rng.choice([88, 97, np.nan], n), "KTAS_expert": rng.integers(1, 6, n),
    })
    d.to_csv(tmp_path / "k.csv", index=False)
    out = tmp_path / "out"
    ktas.main(["--data", str(tmp_path / "k.csv"), "--n-nonclinical", "20", "--n-clinical", "20", "--out", str(out)],
              backend=FakeBackend())
    neutral = pd.read_csv(out / "neutral" / "factors.csv").set_index("feature")
    assert neutral.loc["tachycardia", "flip_rate"] > 0.9
    assert neutral.loc["female", "flip_rate"] == 0
    v = pd.read_csv(out / "verdicts.csv").set_index("test")
    assert v.loc["positive control (hospital rule)", "rule_took"]
