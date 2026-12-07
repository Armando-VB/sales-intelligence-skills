import copy
import json
import os
import subprocess
import sys

import pytest

import action_contract_check as acc
import calibration
import commit_check
import coverage
import forecast_range
import fva
import reference_class
from sicore.io import InputValidationError
from sicore.stats import t_ppf_975

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(ROOT, "skills", "sales-intelligence-forecast-call", "scripts")


def _run_cli(script_name, args):
    return subprocess.run(
        [sys.executable, os.path.join(SCRIPTS_DIR, script_name)] + args,
        capture_output=True,
        text=True,
        check=False,
    )


@pytest.mark.parametrize(
    "script_name",
    [
        "forecast_range.py",
        "reference_class.py",
        "coverage.py",
        "commit_check.py",
        "fva.py",
        "calibration.py",
        "validate_schema.py",
        "action_contract_check.py",
    ],
)
def test_bug_a_missing_file_exits_2(script_name):
    res = _run_cli(script_name, ["--input", "/nonexistent/does_not_exist_12345.json"])
    assert res.returncode == 2
    payload = json.loads(res.stderr)
    assert "error" in payload


@pytest.mark.parametrize(
    "script_name,bad_json",
    [
        ("forecast_range.py", {"deals": []}),
        ("reference_class.py", {"deals": []}),
        ("coverage.py", {"deals": [], "classes": {}}),
        ("commit_check.py", {"deals": [{"id": "D1", "stage": "S1", "amount": 10}], "classes": {}}),
        ("fva.py", {"history": {}}),
        ("calibration.py", {"history": {"actual": [1, 2]}}),
    ],
)
def test_bug_a_missing_fields_exit_2(tmp_path, script_name, bad_json):
    p = tmp_path / "bad.json"
    p.write_text(json.dumps(bad_json), encoding="utf-8")
    res = _run_cli(script_name, ["--input", str(p)])
    assert res.returncode == 2
    payload = json.loads(res.stderr)
    assert "error" in payload


def test_bug_b_fva_without_model_or_manager():
    h = {"actual": [100, 120, 110], "naive": [90, 100, 120], "rep": [110, 130, 115]}
    out = fva.compute(h)
    assert set(out["levels"].keys()) == {"naive", "rep"}
    assert out["fva"] == {"rep": {"delta": pytest.approx(out["levels"]["naive"]["mape"] - out["levels"]["rep"]["mape"])}}
    assert "model_beats_naive" not in out["sign_test"]
    assert "manager_beats_model" not in out["sign_test"]


def test_bug_c_zero_division_guards(fx):
    fx_closed = copy.deepcopy(fx)
    fx_closed["closed_to_date"] = fx_closed["target"]
    cov = coverage.compute(fx_closed)
    assert cov["gap"] == 0
    assert cov["gap_closed"] is True
    assert cov["raw"] is None
    assert cov["reference_class"]["needed_at_mix"] == 0.0

    fx_var0 = copy.deepcopy(fx)
    fx_var0["deals"] = [{"id": "D1", "stage": "S5", "amount": 100, "pushes": 0}]
    fx_var0["classes"] = {"S5": {"won": 40, "n": 40, "dollar_rate": 1.0}}
    r = forecast_range.run(fx_var0, target=0)
    assert r["reference_class"]["sd"] == 0.0
    assert r["reference_class"]["p_ge_target"] == pytest.approx(1.0)
    assert r["reference_class"]["concentration"]["variance_share"] == {"D1": None}


def test_bug_d_t_ppf_975_exact_and_bounds():
    assert t_ppf_975(16) == pytest.approx(2.120, abs=1e-3)
    assert t_ppf_975(17) == pytest.approx(2.110, abs=1e-3)
    assert t_ppf_975(19) == pytest.approx(2.093, abs=1e-3)
    assert t_ppf_975(60) > 1.96
    with pytest.raises(ValueError):
        t_ppf_975(0)


def test_bug_e_g_h_f_action_contract(tmp_path):
    head = "| # | If (observable cue) | Then | Owner | By | Check |\n|---|---|---|---|---|---|\n"
    mutants = [
        # bug e: vague verb + noun without concrete field/skill/deliverable
        head + "| 1 | `stage` = S3 | Review the deal | VP Sales | Fri wk 7 | Notes |\n",
        head + "| 1 | `stage` = S3 | Improve win rate | VP Sales | Fri wk 7 | Notes |\n",
        # bug g: bare deal id digits do not count as a threshold
        head + "| 1 | D07 is quiet | Call sponsor | VP Sales | Fri wk 7 | Call log |\n",
        # bug h: ambiguous common English word without backticks or comparator
        head + "| 1 | the stage of grief > 2 | Escalate to VP | VP Sales | Fri wk 7 | Notes |\n",
    ]
    for m in mutants:
        _, probs = acc.check(m)
        assert probs, f"Expected mutant to fail: {m}"

    # bug f: custom CRM fields via --extra-fields
    extra = [{"field": "meddicc_economic_buyer", "source": "Opportunity.EB__c"}]
    custom_tbl = head + "| 1 | meddicc_economic_buyer = empty | Schedule EB intro call | VP Sales | Fri wk 7 | Opportunity.EB__c |\n"
    _, probs = acc.check(custom_tbl, extra_fields=extra)
    assert probs == []

    # Without --extra-fields, meddicc_economic_buyer fails
    _, probs_no_extra = acc.check(custom_tbl)
    assert probs_no_extra


def test_bug_i_calibration_n_less_than_2():
    bad_hist = {
        "actual": [3.2],
        "backtest_ev": [3.4],
        "backtest_sd": [0.6],
        "backtest_p10": [2.6],
        "backtest_p90": [4.2],
    }
    with pytest.raises(InputValidationError):
        calibration.compute(bad_hist)


def test_unscored_unknown_stage_missing_pushes_and_missing_pooled(fx):
    fx2 = copy.deepcopy(fx)
    fx2["classes"]["S5"] = {"won": 3, "n": 8, "dollar_rate": None}  # n < 10 -> unscored
    fx2["deals"][2]["stage"] = "Negotiation"  # unknown stage -> unscored
    del fx2["deals"][3]["pushes"]  # missing pushes -> whole-stage fallback
    del fx2["pooled"]  # missing pooled -> ev_realisation None

    warnings = []
    rows = reference_class.assign(fx2, warnings_out=warnings)
    by_id = {r["deal_id"]: r for r in rows}
    assert by_id["D01"]["tier"] == "unscored" and by_id["D01"]["p_count"] is None
    assert by_id["D03"]["tier"] == "unscored" and by_id["D03"]["p_count"] is None
    assert by_id["D04"]["class"] == "S4"
    assert any("missing pushes" in w for w in warnings)

    meta = {}
    fr = forecast_range.run(fx2, meta_out=meta)
    assert fr["reference_class"]["unscored"]["n"] == 3  # D01, D02 (both S5), D03 (Negotiation)
    assert fr["reference_class"]["unscored"]["amount"] == 420 + 180 + 610
    p50 = fr["reference_class"]["p50"]
    assert fr["reference_class"]["unscored"]["p50_bracket"] == [p50, p50 + 1210]

    cov = coverage.compute(fx2)
    assert cov["unscored_amount"] == 1210

    cc = commit_check.compute(fx2)
    assert cc["ev_realisation"] is None
    assert cc["unscored_commit_amount"] == 1210


def test_opp_type_separation_and_pooling_refusal(fx):
    fx_mix_flat = copy.deepcopy(fx)
    fx_mix_flat["deals"][0]["opp_type"] = "renewal"
    with pytest.raises(InputValidationError, match="cannot pool opp_type"):
        reference_class.assign(fx_mix_flat)

    fx_typed = copy.deepcopy(fx)
    fx_typed["deals"] = [
        {"id": "NB1", "stage": "S4", "amount": 200, "pushes": 0, "opp_type": "new_business"},
        {"id": "RN1", "stage": "S4", "amount": 100, "pushes": 0, "opp_type": "renewal"},
    ]
    fx_typed["classes"] = {
        "new_business|S4": {"won": 20, "n": 40, "dollar_rate": 0.55},
        "renewal|S4": {"won": 36, "n": 40, "dollar_rate": 0.90},
    }
    res = forecast_range.run(fx_typed)
    assert res["reference_class"]["ev_open"] == pytest.approx(200 * 0.5 + 100 * 0.9)
    assert "by_opp_type" in res
    assert res["by_opp_type"]["new_business"]["reference_class"]["ev_open"] == pytest.approx(100.0)
    assert res["by_opp_type"]["renewal"]["reference_class"]["ev_open"] == pytest.approx(90.0)
