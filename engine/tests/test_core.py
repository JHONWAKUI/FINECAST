import numpy as np, pandas as pd, pytest
from fastapi.testclient import TestClient
import main

def series(n=300):
    idx = pd.date_range("2025-01-01", periods=n)
    return pd.Series(100 + 20 * (idx.dayofweek >= 4) + np.random.default_rng(1).normal(0, 3, n), index=idx)

def test_mape_ignores_zero_actuals(): assert main.mape([0, 100], [10, 90]) == 10.0
def test_mape_all_zero_is_nan(): assert np.isnan(main.mape([0, 0], [1, 1]))

def test_features_do_not_leak_future():
    s = series(); f = main.feats(s)
    lv = s.iloc[12:40].mean()
    assert f["lag1"].iloc[40] * lv == pytest.approx(s.iloc[39])
    assert f["r7"].iloc[40] * lv == pytest.approx(s.iloc[33:40].mean())

def test_lgb_horizon_and_nonnegative():
    s = series(); fc = main.fc_lgb(s, 30)
    assert len(fc) == 30 and (fc.yhat >= 0).all()
    assert fc.ds.iloc[0] == s.index[-1] + pd.Timedelta(days=1)

def test_lgb_weekly_mape_within_target_on_clean_series():
    s = series(); te = s.iloc[-56:]
    p = main.fc_lgb(s.iloc[:-56], 56).set_index("ds").yhat.reindex(te.index)
    assert main.mape(te.resample("W-SUN").sum(), p.resample("W-SUN").sum()) < 20

def test_health(): assert TestClient(main.app).get("/health").json() == {"status": "ok"}

@pytest.mark.parametrize("method,path", [("post", "/import"), ("post", "/forecast"), ("post", "/forecast/start"), ("get", "/forecast/job/1")])
def test_endpoints_require_login(method, path):
    assert getattr(TestClient(main.app), method)(path).status_code in (401, 422)
