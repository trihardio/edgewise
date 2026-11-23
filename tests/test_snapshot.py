import json

import pandas as pd
import pytest
import yaml
from fastapi.testclient import TestClient

import edgewise.api.app as api
from edgewise.data import snapshot

IDX = yaml.safe_load((api.ROOT / "config" / "markets.yaml").read_text(encoding="utf-8"))["idx"]


@pytest.mark.parametrize(("ref", "ara", "arb"), [
    (5675, 6800, 5300),  # Stockbit's BBCA panel after the 2026-11-23 close: ARA 6,800 / ARB 5,300
    (14, 18, 13),        # Rp11–14: ARA 35% (18.9 snaps down), ARB Rp1
    (10, 11, 9),         # Rp1–10: Rp1 each way
    (1, 2, 1),           # never below Rp1
    (200, 270, 186),     # 200 is still the 35% band; ARB 186 sits on the Rp1 grid
    (1000, 1250, 930),   # 25% / 7% on the Rp5 grid
])
def test_idx_limits_match_bei_bands(ref, ara, arb):
    got = snapshot.idx_limits(ref, IDX, today="2026-11-24")
    assert (got["ara"], got["arb"]) == (ara, arb)
    assert got["stale"] is False


def test_idx_limits_flag_stale_rules():
    assert snapshot.idx_limits(1000, IDX, today="2027-01-02")["stale"] is True


def test_idx_tick_bands():
    assert [snapshot.idx_tick(p, IDX["tick_size_bands"]) for p in (199, 200, 499, 500, 1999, 2000, 4999, 5000)] \
        == [1, 2, 2, 5, 5, 10, 10, 25]


def test_levels_split_around_last_and_merge_close_ones():
    idx = pd.date_range("2025-01-01", periods=60, freq="1D", tz="UTC")
    c = pd.Series([100 + (i % 10) for i in range(60)], index=idx, dtype=float)
    df = pd.DataFrame({"open": c, "high": c + 1, "low": c - 1, "close": c, "volume": 1.0})
    lv = snapshot.levels(df)
    last = c.iloc[-1]
    assert all(r["price"] > last for r in lv["above"]) and all(r["price"] <= last for r in lv["below"])
    for side in lv.values():
        prices = [r["price"] for r in side]
        assert prices == sorted(prices, reverse=True) and len(prices) <= snapshot.SIDE_MAX
    labels = " · ".join(r["label"] for side in lv.values() for r in side)
    assert "52-week high" in labels and "Swing high" in labels  # 52w high = 20-day high = swing highs: one row


def test_snapshot_route_on_synthetic_data():
    api._cache.clear()
    r = TestClient(api.app).get("/api/snapshot", params={"symbol": "SYNTH:demo"})
    assert r.status_code == 200
    body = json.loads(r.text, parse_constant=lambda t: pytest.fail(f"non-finite JSON {t}"))
    assert body["market"] == "crypto" and body["limits"] is None
    assert len(body["history"]) == snapshot.HISTORY and body["history"][0]["t"] > body["history"][-1]["t"]
    assert body["stats"]["high_52w"] >= body["last"] >= body["stats"]["low_52w"]
    api._cache.clear()


def test_snapshot_route_rejects_unknown_prefix():
    assert TestClient(api.app).get("/api/snapshot", params={"symbol": "FOO:BAR"}).status_code == 422
