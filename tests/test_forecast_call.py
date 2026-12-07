import pytest
from reference_class import assign
import forecast_range, commit_check, calibration
import coverage, fva
from sicore.stats import wilson, laplace

def test_class_partition(fx):
    c = fx["classes"]
    for s in ("S3", "S4"):
        assert c[f"{s}|<2"]["won"] + c[f"{s}|>=2"]["won"] == c[s]["won"]
        assert c[f"{s}|<2"]["n"] + c[f"{s}|>=2"]["n"] == c[s]["n"]

def test_assignments(fx):
    a = {r["deal_id"]: r["class"] for r in assign(fx)}
    assert a["D04"] == "S4|>=2" and a["D08"] == "S3|>=2" and a["D13"] == "S2" and a["D02"] == "S5"
    assert {a[d] for d in ("D03", "D05", "D06")} == {"S4|<2"}
    assert {a[d] for d in ("D07", "D09", "D10", "D11")} == {"S3|<2"}

def test_distribution_goldens(fx):
    r = forecast_range.run(fx, cost_ratio=2)
    a, b = r["reference_class"], r["size_sensitivity"]
    assert a["ev_open"] == pytest.approx(2130.74, abs=0.01) and b["ev_open"] == pytest.approx(2387.75, abs=0.01)
    assert a["p_ge_target"] == pytest.approx(0.2748, abs=1e-4) and b["p_ge_target"] == pytest.approx(0.4045, abs=1e-4)
    assert a["p_ge_calls"]["3470"] == pytest.approx(0.6633, abs=1e-4)
    assert (a["p10"], a["p50"], a["p90"]) == (2920, 3750, 4690)
    assert (b["p10"], b["p50"], b["p90"]) == (3180, 4010, 4920)
    assert a["sd"] == pytest.approx(672.6, abs=0.05) and b["sd"] == pytest.approx(663.1, abs=0.05)
    assert (a["loss_call"], b["loss_call"]) == (3460, 3720)
    assert abs(a["mass"] - 1) < 1e-9

def test_concentration(fx):
    c = forecast_range.run(fx)["reference_class"]["concentration"]
    assert set(c["top3"]) == {"D03", "D01", "D07"}
    assert c["top3_share"] == pytest.approx(0.5052, abs=1e-4)
    assert c["variance_share"]["D07"] == pytest.approx(0.4132, abs=1e-4)

def test_what_if(fx):
    r = forecast_range.run(fx, {"D07": "S4"})
    assert r["reference_class"]["ev_open"] == pytest.approx(2411.96, abs=0.01)
    assert r["reference_class"]["p50"] == 4100
    assert r["reference_class"]["p_ge_target"] == pytest.approx(0.4494, abs=1e-4)
    assert r["size_sensitivity"]["ev_open"] == pytest.approx(2693.75, abs=0.01)
    assert r["size_sensitivity"]["p50"] == 4400
    assert r["size_sensitivity"]["p_ge_target"] == pytest.approx(0.6243, abs=1e-4)

def test_commit(fx):
    c = commit_check.compute(fx)
    assert c["total"] == 1820
    assert (round(c["ev_reference"], 1), round(c["ev_sensitivity"], 1), round(c["ev_realisation"], 1)) == (1173.6, 1304.7, 1255.8)

def test_coverage(fx):
    c = coverage.compute(fx)
    assert c["reference_class"]["required_at_mix"] == pytest.approx(2.7033, abs=1e-4)
    assert c["reference_class"]["needed_at_mix"] == pytest.approx(6893.4, abs=0.05)
    assert c["size_sensitivity"]["required_at_mix"] == pytest.approx(2.4123, abs=1e-4)
    assert c["pooled_context"]["required"] == pytest.approx(3.7037, abs=1e-4)

def test_backtest(fx):
    c = calibration.compute(fx["history"])
    assert c["inside"] == 6 and round(c["coverage_lo"], 4) == 0.6097
    assert c["t"] == pytest.approx(2.698, abs=1e-3) and c["scale"] == pytest.approx(0.671, abs=1e-3)
    assert c["bias_mean"] == pytest.approx(0.025, abs=1e-9)
    assert c["bias_lo"] == pytest.approx(-0.4681, abs=2e-4) and c["bias_hi"] == pytest.approx(0.5181, abs=2e-4)

def test_fva(fx):
    r = fva.compute(fx["history"])
    assert [round(r["levels"][k]["mape"], 2) for k in ("naive", "model", "rep", "manager")] == [24.53, 10.42, 10.91, 11.44]
    assert [round(r["fva"][k]["delta"], 2) for k in ("model", "rep", "manager")] == [14.11, -0.49, -0.53]
    assert r["sign_test"]["manager"]["p"] == 0.03125 and r["sign_test"]["model_beats_naive"]["p"] == 0.03125
    assert r["sign_test"]["manager_beats_model"]["p"] == 0.21875

def test_low_n_tiers():
    from reference_class import rate
    assert rate({"won": 9, "n": 14})["p"] == 0.625 and rate({"won": 9, "n": 14})["tier"] == "low-n"
    assert rate({"won": 0, "n": 14})["p"] == 0.0625
    assert rate({"won": 3, "n": 8}) == {"tier": "unscored", "n": 8, "p": None}

def test_exact_equals_identical_when_rates_equal(fx):
    for c in fx["classes"].values():
        if c["dollar_rate"] is not None:
            c["dollar_rate"] = c["won"] / c["n"]
    r = forecast_range.run(fx)
    assert r["reference_class"]["p_ge_target"] == pytest.approx(r["size_sensitivity"]["p_ge_target"], abs=1e-12)
