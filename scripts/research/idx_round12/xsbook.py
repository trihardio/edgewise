"""IDX round 12, new family N1 (2026-12-10): a weekly cross-sectional book ranked by a learned score. One run.

PREREG.md part 4 fixes every setting. Bars: the collect.py panel (round 6 bars, 2009-2026, today's listing).
Calendar: IHSG sessions. Signal: the last session of each week, at its close. Eligible: the stock traded that session,
has 260+ sessions of its own, a 20-session median traded value of Rp 1 bn or more and a close of Rp 50 or more.
Features (each stock's own sessions, ranked across eligible stocks to [-0.5, 0.5], missing = 0): returns over 5, 20,
60, 120, 252 sessions; close / 250-session closing high; close / SMA200; close / SMA50; ATR(14) %; log(5-session /
50-session volume); log10 20-session median value; RSI(14); largest daily return of 20 sessions; standard deviation of
daily returns over 60 sessions. Target: the next 20-session open-to-open return, ranked the same way. Ridge (lambda 10)
refitted each January on every earlier cross-section whose target window ended before (35 calendar days purge).
Book B1: top 10 equal weight; each week sell what falls below rank 30, fill free slots from the top. B2: B1 in cash
while breadth(50) < 0.40 at the signal (last reading carried over a missing day). Execution at the next session's
open: buy 0.15% + 10 bps, sell 0.25% + 10 bps. A stock without a bar on the execution day is not bought; a sale on a
day without a bar uses its last close (a small favour, named in the note). Benchmark: equal weight of the eligible
stocks, rebalanced weekly, no costs.

  .venv/bin/python scripts/research/idx_round12/xsbook.py      # writes data/results/research/idx_round12/xsbook.json
"""
from __future__ import annotations

import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect import OUT

from edgewise.data import breadth
from edgewise.data.market import load_ohlcv
from edgewise.ta import indicators as ind

FEATS = ("r5", "r20", "r60", "r120", "r252", "hi250", "ma200", "ma50", "atrp", "volshock", "value", "rsi", "max20", "sd60")
TOP, BUFFER, LAM, PURGE = 10, 30, 10.0, 35
BUY, SELL = 0.0025, 0.0035
TEST = range(2012, 2027)


def stock_frame(p: dict[str, np.ndarray]) -> pd.DataFrame:
    idx = pd.to_datetime(p["day"].astype("datetime64[D]"))
    df = pd.DataFrame({k: p[k].astype(float) for k in ("open", "high", "low", "close", "volume")}, index=idx)
    df = df[~df.index.duplicated(keep="last")]
    c, v, o = df["close"], df["volume"], df["open"]
    ret = c.pct_change()
    f = pd.DataFrame(index=df.index)
    for n in (5, 20, 60, 120, 252):
        f[f"r{n}"] = c / c.shift(n) - 1
    f["hi250"] = c / ind.highest(c, 250) - 1
    f["ma200"] = c / ind.sma(c, 200) - 1
    f["ma50"] = c / ind.sma(c, 50) - 1
    f["atrp"] = ind.atr(df, 14) / c
    f["volshock"] = np.log((v.rolling(5).mean() + 1) / (v.rolling(50).mean() + 1))
    val = (c * v).rolling(20, min_periods=20).median()
    f["value"] = np.log10(val.clip(lower=1))
    f["rsi"] = ind.rsi(c, 14)
    f["max20"] = ret.rolling(20).max()
    f["sd60"] = ret.rolling(60).std()
    f["fwd"] = o.shift(-21) / o.shift(-1) - 1                # entry next open, exit 20 sessions later at the open
    f["fwd_known"] = pd.Series(df.index, index=df.index).shift(-21)  # the day that target is known
    f["ok"] = (np.arange(len(df)) >= 259) & (val >= 1e9).to_numpy() & (c >= 50).to_numpy()
    f["open"], f["close"] = o, c
    return f


def main() -> None:
    with open(OUT / "panel.pkl", "rb") as fh:
        panel = pickle.load(fh)
    ihsg = load_ohlcv("IDX:COMPOSITE", "1d", "2008-01-01", "2026-11-28")
    cal = pd.DatetimeIndex(sorted(set(pd.DatetimeIndex(ihsg.index).tz_convert("Asia/Jakarta").normalize().tz_localize(None))))
    cal = cal[(cal >= "2009-01-01") & (cal < "2026-11-28")]
    wk = pd.Series(cal, index=cal).groupby(cal.to_period("W")).max()  # last session of each week
    sig = pd.DatetimeIndex(wk.to_numpy())
    exe = pd.DatetimeIndex([cal[cal.searchsorted(d, side="right")] if cal.searchsorted(d, side="right") < len(cal) else pd.NaT
                            for d in sig])
    syms = sorted(panel)
    X = np.full((len(sig), len(syms), len(FEATS)), np.nan, dtype=np.float32)
    Y = np.full((len(sig), len(syms)), np.nan, dtype=np.float32)
    YK = np.full((len(sig), len(syms)), np.datetime64("NaT"), dtype="datetime64[D]")
    OK = np.zeros((len(sig), len(syms)), dtype=bool)
    OPEN = np.full((len(cal), len(syms)), np.nan, dtype=np.float32)
    CLOSE = np.full((len(cal), len(syms)), np.nan, dtype=np.float32)
    for j, s in enumerate(syms):
        f = stock_frame(panel[s])
        at = f.reindex(sig)
        X[:, j, :] = at[list(FEATS)].to_numpy(np.float32)
        Y[:, j] = at["fwd"].to_numpy(np.float32)
        YK[:, j] = at["fwd_known"].to_numpy("datetime64[D]")
        OK[:, j] = at["ok"].fillna(False).astype(bool).to_numpy()
        g = f.reindex(cal)
        OPEN[:, j], CLOSE[:, j] = g["open"].to_numpy(np.float32), g["close"].to_numpy(np.float32)
    del panel
    CLOSE = pd.DataFrame(CLOSE).ffill().to_numpy(np.float32)

    def ranked(a: np.ndarray, ok: np.ndarray) -> np.ndarray:
        out = np.zeros_like(a, dtype=float)
        if ok.sum() < 2:
            return out
        r = pd.DataFrame(a[ok]).rank(pct=True).to_numpy() - 0.5
        out[ok] = np.where(np.isfinite(r), r, 0.0)
        return out

    R = np.stack([ranked(X[t], OK[t]) for t in range(len(sig))])          # (weeks, stocks, feats)
    RY = np.stack([ranked(Y[t][:, None], OK[t] & np.isfinite(Y[t]))[:, 0] for t in range(len(sig))])
    b50 = breadth.table("idx")["above50"].ffill().reindex(sig, method="ffill").to_numpy()
    cal_pos = {d: i for i, d in enumerate(cal)}
    score = np.full((len(sig), len(syms)), np.nan)
    coefs = {}
    for y in TEST:
        cut = np.datetime64(f"{y}-01-01") - np.timedelta64(PURGE, "D")
        tr_w = np.flatnonzero(sig < pd.Timestamp(f"{y}-01-01"))
        rows_x, rows_y = [], []
        for t in tr_w:
            m = OK[t] & np.isfinite(Y[t]) & (YK[t] < cut)
            if m.any():
                rows_x.append(R[t][m])
                rows_y.append(RY[t][m])
        Xt, yt = np.concatenate(rows_x), np.concatenate(rows_y)
        A = np.column_stack([np.ones(len(Xt)), Xt])
        pen = np.eye(A.shape[1]) * LAM
        pen[0, 0] = 0
        w = np.linalg.solve(A.T @ A + pen, A.T @ yt)
        coefs[y] = {k: round(float(v), 4) for k, v in zip(("const", *FEATS), w, strict=True)} | {"rows": len(yt)}
        te = np.flatnonzero((sig >= pd.Timestamp(f"{y}-01-01")) & (sig < pd.Timestamp(f"{y + 1}-01-01")))
        for t in te:
            score[t] = np.where(OK[t], R[t] @ w[1:] + w[0], np.nan)

    def book(gated: bool) -> dict:
        held: dict[int, float] = {}  # stock -> entry price
        nav, navs, rets, bench, trades = 1.0, [], [], [], []
        first = int(np.flatnonzero(sig >= pd.Timestamp(f"{TEST[0]}-01-01"))[0])
        for t in range(first, len(sig) - 1):
            if pd.isna(exe[t]) or pd.isna(exe[t + 1]):
                continue
            i0, i1 = cal_pos[exe[t]], cal_pos[exe[t + 1]]
            px0 = np.where(np.isfinite(OPEN[i0]), OPEN[i0], np.nan)
            sc = score[t]
            order = np.argsort(-np.where(np.isfinite(sc), sc, -np.inf))
            rank = np.empty(len(order), int)
            rank[order] = np.arange(len(order))
            want_cash = gated and np.isfinite(b50[t]) and b50[t] < 0.40
            cost = 0.0
            for j in list(held):
                if want_cash or not np.isfinite(sc[j]) or rank[j] >= BUFFER:
                    out_px = px0[j] if np.isfinite(px0[j]) else CLOSE[i0 - 1, j]
                    trades.append(out_px * (1 - SELL) / (held[j] * (1 + BUY)) - 1)
                    cost += SELL / TOP
                    del held[j]
            if not want_cash:
                for j in order:
                    if len(held) >= TOP or not np.isfinite(sc[j]):
                        break
                    if j not in held and np.isfinite(px0[j]):
                        held[j] = float(px0[j])
                        cost += BUY / TOP
            # week: open of this execution day to the next execution day's open (close carried for a missing bar)
            nxt = np.where(np.isfinite(OPEN[i1]), OPEN[i1], CLOSE[i1 - 1])
            gross = np.mean([nxt[j] / px0[j] - 1 if np.isfinite(px0[j]) else nxt[j] / CLOSE[i0 - 1, j] - 1
                             for j in held]) * len(held) / TOP if held else 0.0
            r = gross - cost
            nav *= 1 + r
            rets.append(r)
            navs.append((str(exe[t + 1].date()), nav))
            el = np.flatnonzero(OK[t] & np.isfinite(px0) & np.isfinite(nxt))
            bench.append(float(np.mean(nxt[el] / px0[el] - 1)) if len(el) else 0.0)
        rets, bench = np.asarray(rets), np.asarray(bench)
        years = len(rets) / 52.18
        eq = np.cumprod(1 + rets)
        beq = np.cumprod(1 + bench)
        dd = float((1 - eq / np.maximum.accumulate(eq)).max())
        half = int(np.searchsorted([pd.Timestamp(d) for d, _ in navs], pd.Timestamp("2019-01-01")))

        def cagr(x: np.ndarray) -> float:
            return float(np.prod(1 + x) ** (52.18 / max(len(x), 1)) - 1)
        tr = np.asarray(trades)
        return {"weeks": len(rets), "cagr": round(100 * (eq[-1] ** (1 / years) - 1), 2),
                "bench_cagr": round(100 * (beq[-1] ** (1 / years) - 1), 2),
                "sharpe": round(float(rets.mean() / rets.std() * np.sqrt(52.18)), 2), "max_dd": round(100 * dd, 1),
                "excess_2012_2018": round(100 * (cagr(rets[:half]) - cagr(bench[:half])), 2),
                "excess_2019_2026": round(100 * (cagr(rets[half:]) - cagr(bench[half:])), 2),
                "trades": len(tr), "trade_win": round(100 * float((tr > 0).mean()), 1) if len(tr) else None,
                "trade_avg_pct": round(100 * float(tr.mean()), 2) if len(tr) else None,
                "in_cash_weeks": int(sum(1 for t in range(first, len(sig) - 1) if gated and np.isfinite(b50[t]) and b50[t] < 0.40)),
                "by_year": {str(y): round(100 * float(np.prod(1 + rets[[pd.Timestamp(d).year == y for d, _ in navs]]) - 1), 1)
                            for y in TEST}}

    res = {"stocks": len(syms), "weeks": len(sig), "coefs": coefs, "B1": book(False), "B2": book(True)}
    for k in ("B1", "B2"):
        b = res[k]
        b["pass"] = bool(b["cagr"] >= 10 and b["cagr"] - b["bench_cagr"] >= 5 and b["sharpe"] >= 1.0 and b["max_dd"] <= 25
                         and b["excess_2012_2018"] > 0 and b["excess_2019_2026"] > 0)
    (OUT / "xsbook.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: {kk: vv for kk, vv in res[k].items() if kk != "by_year"} for k in ("B1", "B2")}))
    print("by year B1", res["B1"]["by_year"])
    print("coef 2026", res["coefs"][2026])


if __name__ == "__main__":
    main()
