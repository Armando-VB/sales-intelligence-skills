import csv
import json
import os
import subprocess
import sys

import pytest

import forecast_range
import validate_schema
from sicore.io import InputValidationError

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "shared", "scripts", "validate_schema.py")


def test_salesforce_csv_matches_golden_fixture(tmp_path, fx):
    csv_path = tmp_path / "sf_opps.csv"
    with open(csv_path, "w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["Opportunity ID", "StageName", "Amount", "ForecastCategoryName", "Push Count", "Type"])
        for d in fx["deals"]:
            cat_map = {"commit": "Commit", "best_case": "Best Case", "pipeline": "Pipeline"}
            w.writerow([d["id"], d["stage"], f"${d['amount'] * 1000:,.2f}", cat_map[d["category"]], d["pushes"], "New Business"])

    meta = {
        "period": fx["period"],
        "week_of_period": fx["week_of_period"],
        "target": fx["target"],
        "closed_to_date": fx["closed_to_date"],
        "submitted_calls": fx["submitted_calls"],
        "classes": fx["classes"],
        "pooled": fx["pooled"],
    }
    canonical = validate_schema.convert_csv(str(csv_path), meta=meta, mode="forecast", unit=1000.0)
    assert len(canonical["deals"]) == len(fx["deals"])
    assert canonical["deals"][0]["amount"] == 420
    assert canonical["deals"][0]["opp_type"] == "new_business"

    res = forecast_range.run(canonical, cost_ratio=2)
    assert res["reference_class"]["p_ge_target"] == pytest.approx(0.2748, abs=1e-4)
    assert res["reference_class"]["p50"] == 3750


def test_hubspot_csv_and_pii_warning(tmp_path):
    csv_path = tmp_path / "hs_deals.csv"
    csv_path.write_text(
        "Record ID,Deal Stage,Amount,Forecast category,Deal Type,Contact Email\n"
        "HS1,Negotiation,50000,Commit,Renewal,buyer@acme.example\n",
        encoding="utf-8",
    )
    out = validate_schema.convert_csv(str(csv_path), unit=1000.0)
    assert out["deals"] == [
        {"id": "HS1", "amount": 50, "stage": "Negotiation", "category": "commit", "opp_type": "renewal"}
    ]
    assert any("PII" in w for w in out["warnings"])


def test_won_only_win_loss_rejected_and_missing_col_exits_2(tmp_path):
    won_csv = tmp_path / "won_only.csv"
    won_csv.write_text("Opportunity ID,IsWon,Amount\nO1,Closed Won,10000\nO2,true,20000\n", encoding="utf-8")
    with pytest.raises(InputValidationError, match="won-only"):
        validate_schema.convert_csv(str(won_csv), mode="win-loss")

    bad_csv = tmp_path / "missing_stage.csv"
    bad_csv.write_text("Opportunity ID,Amount\nO1,10000\n", encoding="utf-8")
    res = subprocess.run(
        [sys.executable, SCRIPT, "--csv", str(bad_csv), "--mode", "forecast"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert res.returncode == 2
    payload = json.loads(res.stderr)
    assert "stage" in payload["missing"]
