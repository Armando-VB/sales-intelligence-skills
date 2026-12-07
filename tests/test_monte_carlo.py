import copy
import time

import pytest

import forecast_range
from sicore.io import InputValidationError


def test_monte_carlo_matches_exact_and_is_deterministic(fx):
    exact = forecast_range.run(fx, cost_ratio=2, method="exact")
    meta1, meta2 = {}, {}
    mc1 = forecast_range.run(fx, cost_ratio=2, method="mc", seed=42, draws=20000, meta_out=meta1)
    mc2 = forecast_range.run(fx, cost_ratio=2, method="mc", seed=42, draws=20000, meta_out=meta2)

    assert meta1["method"] == "monte_carlo"
    assert mc1 == mc2
    assert abs(mc1["reference_class"]["p_ge_target"] - exact["reference_class"]["p_ge_target"]) < 0.008
    assert mc1["reference_class"]["mc_se_target"] < 0.005


def test_float_cents_auto_mc_and_exact_refusal(fx):
    fx_float = copy.deepcopy(fx)
    fx_float["deals"] = [
        {"id": f"F{i:02d}", "stage": "S3", "amount": 12345.67 + i * 137.19, "pushes": 0}
        for i in range(22)
    ]
    fx_float["target"] = 150000
    fx_float["closed_to_date"] = 10000

    with pytest.raises(InputValidationError, match="integer amounts"):
        forecast_range.run(fx_float, method="exact")

    meta = {}
    t0 = time.perf_counter()
    res = forecast_range.run(fx_float, method="auto", seed=42, draws=5000, meta_out=meta)
    dt = time.perf_counter() - t0
    assert meta["method"] == "monte_carlo"
    assert dt < 2.0
    assert 0.0 <= res["reference_class"]["p_ge_target"] <= 1.0


def test_3000_deals_scale_under_10_seconds(fx):
    fx_big = copy.deepcopy(fx)
    fx_big["deals"] = [
        {"id": f"B{i:04d}", "stage": "S3", "amount": 50 + (i % 200), "pushes": i % 3}
        for i in range(3000)
    ]
    fx_big["target"] = 180000
    fx_big["closed_to_date"] = 10000

    meta = {}
    t0 = time.perf_counter()
    res = forecast_range.run(fx_big, method="auto", seed=42, draws=20000, meta_out=meta)
    dt = time.perf_counter() - t0
    assert meta["method"] == "monte_carlo"
    assert dt < 10.0
    assert res["reference_class"]["ev_open"] > 0
