"""Checker, crypto round 11, claim 3: 7-day short of the Binance perp after an Upbit KRW listing notice.

Own code. Notice time from korean_notices/events.csv (LIST_KRW, holdout). Entry = open of the first 1h bar opening at
least 5 min after the notice. Exit = close of the last bar before entry + 168 h; a bar whose high reaches 2x the entry
open closes the short at 2x (at the open if it gaps over); a gap over 24 h = halt, out at the last close.
Funding: every settlement of funding + funding_archive in (entry, exit], a short receives rate x notional, notional =
price at the settlement / entry price (also reported at constant notional). Costs: fee 0.05% a side, slippage 30 bps a
side; 2x = fee and slippage doubled, paid funding doubled.
Sample: SENT, LPT, HYPER + 22 other holdout trades drawn with seed 20261208. Compared with holdout_trades.csv.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
C = ROOT / "data" / "cache" / "binance_vision"
KN = ROOT / "data" / "results" / "research" / "crypto_round11" / "korean_notices"
OUT = ROOT / "data" / "results" / "research" / "crypto_round11" / "checker"
FEE, SLIP = 0.0005, 0.0030
BAR_END = pd.Timestamp("2026-11-01", tz="UTC")
S1 = pd.Timedelta(seconds=1)


def bars(sym: str) -> pd.DataFrame:
    f = C / "perp_1h" / f"{sym}.parquet"
    if not f.exists():
        f = ROOT / "data" / "cache" / "round10_event_shorts" / "perp_1h" / f"{sym}.parquet"
    d = pd.read_parquet(f, columns=["open", "high", "low", "close", "quote_volume"])
    return d[(d["quote_volume"] > 0) & (d.index < BAR_END)]


def funding(sym: str) -> pd.Series:
    parts = [pd.read_parquet(p)["rate"] for p in (C / "funding" / f"{sym}.parquet", C / "funding_archive" / f"{sym}.parquet")
             if p.exists()]
    if not parts:
        return pd.Series(dtype=float, index=pd.DatetimeIndex([], tz="UTC"))
    s = pd.concat(parts)
    return s[~s.index.duplicated()].sort_index()


def trade(sym: str, t_notice: pd.Timestamp) -> dict:
    b = bars(sym)
    i0 = int(np.searchsorted(b.index, t_notice + pd.Timedelta(minutes=5), side="left"))
    t0 = b.index[i0]
    o0 = float(b["open"].iloc[i0])
    end = t0 + pd.Timedelta(hours=168)
    w = b[(b.index >= t0) & (b.index < end)]
    reason, px, t_exit = "time", float(w["close"].iloc[-1]), w.index[-1] + pd.Timedelta(hours=1)
    prev = t0
    for t, r in w.iterrows():
        if t - prev > pd.Timedelta(hours=24):
            reason, t_exit = "halted", prev + pd.Timedelta(hours=1)
            px = float(b.loc[prev, "close"])
            break
        if r["high"] >= 2 * o0:
            reason, px, t_exit = "liq", max(2 * o0, float(r["open"])), t
            break
        prev = t
    if reason == "time" and w.index[-1] + pd.Timedelta(hours=1) < end:
        reason = "data_end_or_halt"
    fr = funding(sym)
    s = fr[(fr.index > t0 + S1) & (fr.index <= t_exit + S1)]
    # notional at each settlement: the close of the hour bar that ends at the settlement
    pxs = b["close"].reindex(s.index.floor("h") - pd.Timedelta(hours=1), method="ffill").to_numpy() / o0
    leg = s.to_numpy() * pxs                      # short's receipt (negative = paid), fraction of entry notional
    gross_raw = 1 - px / o0

    def net(k: float) -> tuple[float, float, float]:
        sl, fe = SLIP * k, FEE * k
        g = 1 - px * (1 + sl) / (o0 * (1 - sl))
        f = float(np.where(leg < 0, leg * k, leg).sum()) if len(fr) else -0.0001 * k * (t_exit - t0) / pd.Timedelta(hours=8)
        return g, f, g - fe - fe * px * (1 + sl) / (o0 * (1 - sl)) + f
    g1, f1, n1 = net(1.0)
    _, _, n2 = net(2.0)
    gaps = s.index.to_series().diff().dt.total_seconds().div(3600).round(2)
    return {"sym": sym, "notice": t_notice, "entry": t0, "exit": t_exit, "reason": reason, "gross_raw": gross_raw,
            "gross": g1, "fund": f1, "fund_const_notional": float(s.sum()), "net_1x": n1, "net_2x": n2,
            "settlements": len(s), "min_rate": float(s.min()) if len(s) else np.nan,
            "interval_h": float(gaps.median()) if len(s) > 1 else np.nan, "paid": f1 < 0, "funding_file": bool(len(fr))}


def spike(sym: str, t_notice: pd.Timestamp) -> dict:
    b = bars(sym)
    h0 = t_notice.floor("h")
    base = b.loc[(b.index >= h0 - pd.Timedelta(hours=24)) & (b.index < h0), "quote_volume"].median()
    win = b.loc[(b.index >= h0 - pd.Timedelta(hours=3)) & (b.index <= h0 + pd.Timedelta(hours=3)), "quote_volume"]
    rel = {int((t - h0) / pd.Timedelta(hours=1)): round(float(v / base), 1) for t, v in win.items()}
    return {"sym": sym, "notice_utc": str(t_notice), "qv_vs_prior_24h_median_by_hour_offset": rel,
            "max_at_offset": max(rel, key=rel.get)}


def main() -> None:
    ev = pd.read_csv(KN / "events.csv", parse_dates=["t"])
    ev = ev[(ev["type"] == "LIST_KRW") & (ev["window"] == "holdout") & ev["perp_exists"]]
    tt = pd.read_csv(KN / "holdout_trades.csv", parse_dates=["t", "entry", "exit"])
    must = tt[tt["sym"].isin(["SENTUSDT", "LPTUSDT", "HYPERUSDT"])]
    rest = tt.drop(index=must.index).sample(22, random_state=20261208)
    samp = pd.concat([must, rest])
    rows = []
    for x in samp.itertuples():
        e = ev[(ev["perp"] == x.sym) & ((ev["t"] - x.t).abs() < pd.Timedelta(minutes=1))]
        assert len(e) >= 1, f"{x.sym} {x.t} not in events.csv"
        r = trade(x.sym, e["t"].iloc[0])
        r.update({"t_gross": x.gross, "t_fund": x.fund, "t_ret": x.ret, "t_ret2": x.ret2, "t_reason": x.reason,
                  "t_exit": x.exit, "same_entry": r["entry"] == x.entry})
        rows.append(r)
    D = pd.DataFrame(rows)
    D.to_csv(OUT / "kn_sample.csv", index=False)
    dif = lambda a, b: float((D[a] - D[b]).abs().max())
    summ = {"sample": len(D), "same_entry_bar": int(D["same_entry"].sum()),
            "same_reason": int((D["reason"].str[:3] == D["t_reason"].str[:3]).sum()),
            "max_abs_diff": {"gross": dif("gross", "t_gross"), "fund": dif("fund", "t_fund"), "net_1x": dif("net_1x", "t_ret"),
                             "net_2x": dif("net_2x", "t_ret2")},
            "mine": {"gross_median": D["gross"].median(), "gross_raw_median": D["gross_raw"].median(),
                     "gross_win_pct": 100 * (D["gross"] > 0).mean(), "fund_mean": D["fund"].mean(),
                     "paid_pct": 100 * D["paid"].mean(), "net_1x_mean": D["net_1x"].mean(), "net_2x_mean": D["net_2x"].mean(),
                     "liq": int((D["reason"] == "liq").sum())},
            "tester_same_trades": {"gross_median": D["t_gross"].median(), "fund_mean": D["t_fund"].mean(),
                                   "net_1x_mean": D["t_ret"].mean(), "net_2x_mean": D["t_ret2"].mean()},
            "tester_all_112": {"gross_median": tt["gross"].median(), "gross_win_pct": 100 * (tt["gross"] > 0).mean(),
                               "fund_mean": tt["fund"].mean(), "paid_pct": 100 * (tt["fund"] < 0).mean(),
                               "net_1x_mean": tt["ret"].mean(), "net_2x_mean": tt["ret2"].mean(),
                               "liq": int(tt["reason"].str.startswith("liq").sum()),
                               "net_1x_mean_loss_capped_at_margin": tt["ret"].clip(lower=-1).mean()}}
    three = D[D["sym"].isin(["SENTUSDT", "LPTUSDT", "HYPERUSDT"])][
        ["sym", "entry", "exit", "reason", "settlements", "interval_h", "min_rate", "fund", "fund_const_notional", "t_fund",
         "gross", "t_gross", "net_1x", "t_ret"]]
    summ["three"] = three.astype(str).to_dict("records")
    sp = [spike(x.sym, ev[(ev["perp"] == x.sym) & ((ev["t"] - x.t).abs() < pd.Timedelta(minutes=1))]["t"].iloc[0])
          for x in pd.concat([must, rest.head(2)]).itertuples()]
    summ["volume_spike"] = sp
    (OUT / "kn_check.json").write_text(json.dumps(summ, indent=1, default=str))
    print(json.dumps({k: v for k, v in summ.items() if k not in ("three", "volume_spike")}, default=str))
    for r in summ["three"]:
        print({k: (v[:10] if k in ("entry", "exit") else v[:8]) for k, v in r.items()})
    for r in sp:
        print(r)


if __name__ == "__main__":
    main()
