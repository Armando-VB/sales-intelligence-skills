import copy
import json
import os
import subprocess
import sys

import pytest

import action_contract_check as acc
import forecast_range
import reference_class
import validate_schema
from sicore import VERSION
from sicore.io import InputValidationError

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS_DIR = os.path.join(ROOT, "skills", "sales-intelligence-forecast-call", "scripts")


def test_1_mixed_typed_and_flat_classes_rejected(fx):
    fx_mixed = copy.deepcopy(fx)
    fx_mixed["classes"]["renewal|S5"] = {"won": 30, "n": 35, "dollar_rate": 0.9}
    with pytest.raises(InputValidationError, match="cannot mix typed"):
        reference_class.assign(fx_mixed)


def test_2_closed_crm_rows_excluded_in_forecast_mode(tmp_path):
    csv_path = tmp_path / "all_opps.csv"
    csv_path.write_text(
        "Opportunity ID,StageName,Amount,ForecastCategoryName,Type\n"
        "O1,Negotiation,100000,Commit,New Customer\n"
        "O2,Closed Won,250000,Closed,New Customer\n"
        "O3,Closed Lost,180000,Omitted,New Customer\n",
        encoding="utf-8",
    )
    out = validate_schema.convert_csv(str(csv_path), mode="forecast", unit=1000.0)
    assert out["inputs"]["excluded_closed_rows"] == 2
    assert len(out["deals"]) == 1
    assert out["deals"][0]["id"] == "O1"
    assert any("excluded 2 closed row" in w for w in out["warnings"])


def test_3_salesforce_and_hubspot_opp_type_normalization_and_unknown_rejection(tmp_path):
    csv_path = tmp_path / "types.csv"
    csv_path.write_text(
        "Opportunity ID,StageName,Amount,Type\n"
        "O1,S3,100000,New Customer\n"
        "O2,S3,150000,Existing Customer - Upgrade\n"
        "O3,S3,200000,existingbusiness\n",
        encoding="utf-8",
    )
    out = validate_schema.convert_csv(str(csv_path), unit=1000.0)
    assert [d["opp_type"] for d in out["deals"]] == ["new_business", "expansion", "expansion"]

    bad_csv = tmp_path / "unknown_type.csv"
    bad_csv.write_text("Opportunity ID,StageName,Amount,Type\nO1,S3,100000,Partner Referral\n", encoding="utf-8")
    with pytest.raises(InputValidationError, match="unrecognized opp_type"):
        validate_schema.convert_csv(str(bad_csv), unit=1000.0)

    mapped = validate_schema.convert_csv(str(bad_csv), unit=1000.0, opp_type_map={"Partner Referral": "new_business"})
    assert mapped["deals"][0]["opp_type"] == "new_business"


def test_4_multicurrency_rejected_unless_converted(tmp_path):
    multi_csv = tmp_path / "multi_curr.csv"
    multi_csv.write_text(
        "Opportunity ID,StageName,Amount,Amount Currency\n"
        "O1,S3,100000,USD\n"
        "O2,S3,80000,EUR\n",
        encoding="utf-8",
    )
    with pytest.raises(InputValidationError, match="multiple currencies"):
        validate_schema.convert_csv(str(multi_csv), unit=1000.0)

    sym_csv = tmp_path / "multi_sym.csv"
    sym_csv.write_text(
        "Opportunity ID,StageName,Amount\n"
        "O1,S3,$100000\n"
        "O2,S3,€80000\n",
        encoding="utf-8",
    )
    with pytest.raises(InputValidationError, match="multiple currencies"):
        validate_schema.convert_csv(str(sym_csv), unit=1000.0)

    conv_csv = tmp_path / "converted.csv"
    conv_csv.write_text(
        "Opportunity ID,StageName,Amount (converted),Amount Currency\n"
        "O1,S3,100000,USD\n"
        "O2,S3,88000,EUR\n",
        encoding="utf-8",
    )
    out = validate_schema.convert_csv(str(conv_csv), unit=1000.0)
    assert [d["amount"] for d in out["deals"]] == [100, 88]


def test_5_duplicate_ids_rejected_in_csv_and_json(tmp_path, fx):
    dup_csv = tmp_path / "dups.csv"
    dup_csv.write_text(
        "Opportunity ID,StageName,Amount\n"
        "O1,S3,10000\n"
        "O1,S4,20000\n",
        encoding="utf-8",
    )
    with pytest.raises(InputValidationError, match="duplicate opportunity id"):
        validate_schema.convert_csv(str(dup_csv))

    fx_dup = copy.deepcopy(fx)
    fx_dup["deals"].append(copy.deepcopy(fx_dup["deals"][0]))
    with pytest.raises(InputValidationError, match="duplicate deal id"):
        reference_class.assign(fx_dup)


def test_6_ambiguous_dates_and_explicit_date_format(tmp_path):
    ambig_csv = tmp_path / "ambig.csv"
    ambig_csv.write_text("Opportunity ID,StageName,Amount,CloseDate\nO1,S3,10000,05/03/2026\n", encoding="utf-8")
    with pytest.raises(InputValidationError, match="ambiguous date"):
        validate_schema.convert_csv(str(ambig_csv), date_format="auto")

    out_dmy = validate_schema.convert_csv(str(ambig_csv), date_format="dmy")
    assert out_dmy["deals"][0]["close_date"] == "2026-03-05"

    out_mdy = validate_schema.convert_csv(str(ambig_csv), date_format="mdy")
    assert out_mdy["deals"][0]["close_date"] == "2026-05-03"

    inferred_dmy = tmp_path / "latam.csv"
    inferred_dmy.write_text(
        "Opportunity ID,StageName,Amount,CloseDate\n"
        "O1,S3,10000,05/03/2026\n"
        "O2,S3,20000,25/03/2026\n",
        encoding="utf-8",
    )
    out_auto = validate_schema.convert_csv(str(inferred_dmy), date_format="auto")
    assert out_auto["inputs"]["date_format"] == "dmy"
    assert [d["close_date"] for d in out_auto["deals"]] == ["2026-03-05", "2026-03-25"]


def test_7_by_opp_type_target_semantics(fx):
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
    assert res["by_opp_type"]["new_business"]["reference_class"]["p_ge_target"] is None
    assert res["by_opp_type"]["new_business"]["reference_class"]["ev_total"] is None

    fx_with_targets = copy.deepcopy(fx_typed)
    fx_with_targets["targets_by_opp_type"] = {"new_business": 150, "renewal": 90}
    res2 = forecast_range.run(fx_with_targets)
    assert res2["by_opp_type"]["new_business"]["reference_class"]["p_ge_target"] == pytest.approx(0.5)
    assert res2["by_opp_type"]["renewal"]["reference_class"]["p_ge_target"] == pytest.approx(0.9)


def test_8_invalid_class_counts_and_dollar_rate_rejected(fx):
    fx_bad_won = copy.deepcopy(fx)
    fx_bad_won["classes"]["S5"]["won"] = 50
    with pytest.raises(InputValidationError, match="invalid counts"):
        reference_class.assign(fx_bad_won)

    fx_bad_dr = copy.deepcopy(fx)
    fx_bad_dr["classes"]["S5"]["dollar_rate"] = 1.25
    with pytest.raises(InputValidationError, match="dollar_rate"):
        reference_class.assign(fx_bad_dr)


def test_9_action_contract_tightened_mutants():
    head = "| # | If (observable cue) | Then | Owner | By | Check |\n|---|---|---|---|---|---|\n"
    mutants = [
        head + "| 1 | `stage` = S3 | Review the plan | VP Sales | Fri wk 7 | Notes |\n",
        head + "| 1 | `stage` = S3 | Monitor the owner | VP Sales | Fri wk 7 | Notes |\n",
        head + "| 1 | no snapshot interest from buyer | Schedule EB intro | VP Sales | Fri wk 7 | Log |\n",
        head + "| 1 | the stage is still unclear | Ask rep for update | VP Sales | Fri wk 7 | Log |\n",
    ]
    for m in mutants:
        _, probs = acc.check(m)
        assert probs, f"Expected tightened mutant to fail: {m}"


def test_10_missing_opp_type_in_typed_mode_warns(fx):
    fx_typed = copy.deepcopy(fx)
    fx_typed["deals"] = [
        {"id": "D1", "stage": "S4", "amount": 200, "pushes": 0},  # omitted -> defaults to new_business
        {"id": "D2", "stage": "S4", "amount": 100, "pushes": 0, "opp_type": "renewal"},
    ]
    fx_typed["classes"] = {
        "new_business|S4": {"won": 20, "n": 40, "dollar_rate": 0.55},
        "renewal|S4": {"won": 36, "n": 40, "dollar_rate": 0.90},
    }
    warnings = []
    rows = reference_class.assign(fx_typed, warnings_out=warnings)
    assert rows[0]["opp_type"] == "new_business"
    assert any("missing opp_type" in w for w in warnings)


def test_11_cli_outputs_report_current_version():
    fx_path = os.path.join(ROOT, "fixtures", "forecast_call_q3_week7.json")
    for script in ("forecast_range.py", "reference_class.py", "coverage.py", "commit_check.py", "fva.py", "calibration.py"):
        res = subprocess.run(
            [sys.executable, os.path.join(SCRIPTS_DIR, script), "--input", fx_path],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(res.stdout)
        assert payload["version"] == VERSION == "0.1.2"
