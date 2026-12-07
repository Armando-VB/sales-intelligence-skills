import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for p in ("shared", "shared/scripts", "skills/sales-intelligence-forecast-call/scripts"):
    sys.path.insert(0, os.path.join(ROOT, p))
import pytest

@pytest.fixture(scope="session")
def fx():
    return json.load(open(os.path.join(ROOT, "fixtures", "forecast_call_q3_week7.json")))
