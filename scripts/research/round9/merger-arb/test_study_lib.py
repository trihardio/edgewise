"""Self-checks for study_lib: run with  .venv/bin/python -I scripts/research/round9/merger-arb/test_study_lib.py  (no network)."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import study_lib as L

def bars(closes, start="2024-01-01"):
    ix = pd.bdate_range(start, periods=len(closes))
    c = pd.Series(closes, index=ix, dtype=float)
    return pd.DataFrame({"Open": c, "High": c * 1.01, "Low": c * 0.99, "Close": c, "Volume": 1e6, "Stock Splits": 0.0}, index=ix).pipe(L.unsplit)

def leaky_entry_info(b, stmt, offer):
    """PLANTED LEAK: decides 'trade' from the lowest close of the 5 sessions AFTER entry. The causality check below must flag this."""
    e = L.entry_info(b, stmt, offer)
    if "entry_date" in e:
        fut = b.loc[b.index > e["entry_date"]].Close.head(5).min()
        e["status"] = "trade" if fut < offer else "above_offer"
    return e

def causal(fn, b, stmt, offer):
    """Garbage after the entry bar must not change anything the entry decision reports."""
    e0 = fn(b, stmt, offer)
    if "entry_date" not in e0: return True
    b2 = b.copy(); b2.loc[b2.index > e0["entry_date"], ["Open", "High", "Low", "Close"]] = np.random.default_rng(1).uniform(500, 1000, (int((b2.index > e0["entry_date"]).sum()), 4))
    return fn(b2, stmt, offer) == e0

def main():
    stmt = pd.Timestamp("2024-01-10")
    closes = [100] * 8 + [98, 99, 99, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100, 100]
    b = bars(closes)
    ev = pd.Series(dict(ticker="TST", stmt_date=stmt, offer_price=110.0, period_end=pd.Timestamp("2024-02-09"), payment_date=pd.NaT, outcome="completed", cancel_date=pd.NaT))
    r = L.evaluate(ev, b)
    # entry is the session after the statement day (2024-01-11), never the statement day itself
    assert str(r["entry_date"]) == "2024-01-11", r
    # exit A arithmetic: buy at close*(1+10bp)*(1.0015), receive the offer
    cost = r["entry_close"] * 1.001 * 1.0015
    assert abs(r["net_a"] - (110 / cost - 1)) < 1e-12
    assert r["payment_assumed"] is True and str(r["exit_a_date"]) == "2024-02-21"      # period end + 12 days
    # exit B arithmetic
    xb = float(b.loc[pd.Timestamp(r["exit_b_date"]), "Close"]); assert abs(r["net_b"] - (xb * 0.999 * 0.9975 / cost - 1)) < 1e-12
    # price at or above the offer -> no trade
    assert L.evaluate(ev.copy().set_axis(ev.index).pipe(lambda s: s.__setitem__("offer_price", 98.0) or s), b)["status"] == "above_offer"
    # cancelled deal: sell at the first close after the cancellation
    evc = ev.copy(); evc["outcome"] = "cancelled"; evc["cancel_date"] = pd.Timestamp("2024-01-25")
    rc = L.evaluate(evc, b); assert rc["exit_a_kind"] == "cancelled_sell" and str(rc["exit_a_date"]) == "2024-01-26", rc
    # a split after the event is undone: Yahoo shows 10 for bars before a 10:1 split (raw 100); un-splitting returns 100, later bars stay 10
    h = bars([10.0] * 10, "2024-01-01").drop(columns=["split_after"]); h["Stock Splits"] = 0.0; h.loc[h.index[5], "Stock Splits"] = 10.0
    u = L.unsplit(h); assert abs(u.Close.iloc[0] - 100) < 1e-9 and abs(u.Close.iloc[4] - 100) < 1e-9 and abs(u.Close.iloc[5] - 10) < 1e-9 and abs(u.Volume.iloc[0] - 1e5) < 1e-6
    # causality: the real entry rule is invariant to later bars; the planted leak is caught
    assert causal(L.entry_info, b, stmt, 110.0) is True
    assert causal(leaky_entry_info, b, stmt, 100.5) is False, "the check missed a planted leak"
    # tick bands come from config/markets.yaml
    assert (L.tick(50), L.tick(300), L.tick(1000), L.tick(3000), L.tick(8000)) == (1, 2, 5, 10, 25)
    # Yahoo adjusted closes are rejected off-tick, accepted on-tick; IDX closes are not tested
    assert L.on_tick_grid(2030.0) and L.on_tick_grid(8075.0) and not L.on_tick_grid(199.388) and not L.on_tick_grid(1153.783)
    badb = bars([199.388] * 40); evb = ev.copy(); evb["offer_price"] = 520.0
    assert L.evaluate(evb, badb, "yahoo")["status"] == "yahoo_close_adjusted_off_tick" and L.evaluate(evb, badb, "idx")["status"] == "trade"
    print("all checks passed")

if __name__ == "__main__":
    main()
