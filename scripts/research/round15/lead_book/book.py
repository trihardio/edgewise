"""Round 15 lead: the crypto forced-flow book, measured as one account (2026-12-13).

Three parts that passed their own tests, at the sizes the app trades them today:
  LDS  Listing Decay Short, 1% risk (bot FLAT, D-177): round 11 sizing_book trade lists (`r`, `r_2x`, real funding).
  DNS  Delisting Notice Short at the tested entry (first hourly open >= 5 min after the notice), 0.25% (FLAT since
       round 15): round 15 W3 `partA_trades.csv`, cell A-H, k = 1 and 2 (cost multiplier).
  V36  weekly BTC/ETH iron condor, max loss = 0.25% of equity (options.py size()): round 14 W3 fin_trades_V36.csv.
       It has no 2x-cost column; its 1x R is used in the 2x book too (stated in the report).
Out-of-sample window for all three: 2024-07-01 .. 2026-10-31 (LDS holdout, DNS validation, V36 validation).
Capped at max_open_risk_pct 5% (the median of 50 same-time orders); each trade books R x risk on the account at its exit (compounded). Monte Carlo: 5,000 draws of calendar weeks with
replacement (weekly block bootstrap keeps same-week trades together).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
OUT = Path(__file__).resolve().parent / "out"
RISK = {"LDS": 0.01, "DNS": 0.0025, "V36": 0.0025}
START, END = pd.Timestamp("2024-07-01", tz="UTC"), pd.Timestamp("2026-11-01", tz="UTC")


def parts() -> pd.DataFrame:
    sb = ROOT / "data/results/research/crypto_round11/sizing_book"
    lds = pd.concat([pd.read_csv(sb / f"lds_{p}.csv") for p in ("design", "holdout")])
    lds = pd.DataFrame({"part": "LDS", "entry": pd.to_datetime(lds.entry_time, utc=True),
                        "exit": pd.to_datetime(lds.exit_time, utc=True), "r1": lds.r, "r2": lds.r_2x})
    dns = pd.read_csv(ROOT / "scripts/research/round15/w3_events/out/partA_trades.csv")
    dns = dns[dns.cell == "A-H"]
    one, two = dns[dns.k == 1.0], dns[dns.k == 2.0]
    key = ["sym", "t"]
    m = one.merge(two[key + ["R"]], on=key, suffixes=("", "_2x"))
    assert len(m) == len(one), "every 1x DNS trade needs its 2x twin"
    dns = pd.DataFrame({"part": "DNS", "entry": pd.to_datetime(m.entry_time, utc=True),
                        "exit": pd.to_datetime(m.exit_time, utc=True), "r1": m.R, "r2": m.R_2x})
    v = pd.read_csv(ROOT / "scripts/research/round14/w3_options/out/fin_trades_V36.csv")
    v36 = pd.DataFrame({"part": "V36", "entry": pd.to_datetime(v["entry"], utc=True),
                        "exit": pd.to_datetime(v["exit"], utc=True), "r1": v.R, "r2": v.R})
    t = pd.concat([lds, dns, v36], ignore_index=True)
    return t[(t.exit >= START) & (t.exit < END)].sort_values("exit").reset_index(drop=True)


def curve(t: pd.DataFrame, col: str) -> tuple[float, float]:
    """Total return and max drawdown (fractions) of the compounded account."""
    eq = np.cumprod(1 + t[col].to_numpy() * t.part.map(RISK).to_numpy())
    eq = np.concatenate([[1.0], eq])
    return float(eq[-1] - 1), float((eq / np.maximum.accumulate(eq) - 1).min())


def bootstrap(t: pd.DataFrame, col: str, draws: int = 5000, seed: int = 15) -> dict[str, list[float]]:
    rng = np.random.default_rng(seed)
    wk = t.exit.dt.tz_convert(None).dt.to_period("W")
    weeks = pd.period_range(START.tz_convert(None), END.tz_convert(None), freq="W")
    groups = {w: g for w, g in t.groupby(wk)}
    tot, dd = [], []
    for _ in range(draws):
        pick = rng.integers(0, len(weeks), len(weeks))
        rows = [groups[weeks[i]] for i in pick if weeks[i] in groups]
        s = pd.concat(rows) if rows else t.iloc[:0]
        a, b = curve(s, col)
        tot.append(a)
        dd.append(b)
    q = lambda x: [round(100 * float(np.percentile(x, p)), 1) for p in (5, 50, 95)]  # noqa: E731
    return {"total_pct_5_50_95": q(tot), "maxdd_pct_5_50_95": q(dd), "p_loss": round(float(np.mean(np.array(tot) < 0)), 3)}


def capped(t: pd.DataFrame, seed: int, cap: float = 0.05) -> pd.DataFrame:
    """The trades a real account takes under config/risk.yaml max_open_risk_pct (5%): a new trade is skipped when the
    open risk plus its own would pass the cap. Same-time entries in a seeded random order (D-191)."""
    rng = np.random.default_rng(seed)
    order = t.assign(tie=rng.random(len(t))).sort_values(["entry", "tie"])
    open_: list[tuple[pd.Timestamp, float]] = []
    keep = []
    for i, r in order.iterrows():
        open_ = [(b, x) for b, x in open_ if b > r.entry]
        risk = RISK[r.part]
        if sum(x for _, x in open_) + risk <= cap + 1e-12:
            open_.append((r.exit, risk))
            keep.append(i)
    return t.loc[sorted(keep)]


def main() -> None:
    OUT.mkdir(exist_ok=True)
    full = parts()
    res: dict = {"window": [str(START.date()), str((END - pd.Timedelta(days=1)).date())], "risk": RISK,
                 "uncapped": {c: {**dict(zip(("total_pct", "maxdd_pct"), (round(100 * x, 1) for x in curve(full, c)))),
                                  "mc": bootstrap(full, c)} for c in ("r1", "r2")}}
    runs = [capped(full, s) for s in range(50)]
    tot = [curve(x, "r1")[0] for x in runs]
    med = int(np.argsort(tot)[len(tot) // 2])
    t = runs[med]
    res["capped_orders"] = {"total_pct_min_med_max": [round(100 * f(tot), 1) for f in (min, np.median, max)],
                            "taken_of": [len(t), len(full)]}
    for col, name in (("r1", "1x"), ("r2", "2x")):
        tot, dd = curve(t, col)
        res[name] = {"total_pct": round(100 * tot, 1), "maxdd_pct": round(100 * dd, 1), "mc": bootstrap(t, col)}
        by = {}
        for part, g in t.groupby("part"):
            a, b = curve(g, col)
            by[part] = {"trades": len(g), "mean_r": round(float(g[col].mean()), 3), "total_pct": round(100 * a, 1),
                        "maxdd_pct": round(100 * b, 1)}
        res[name]["parts"] = by
        res[name]["years"] = {str(y): round(100 * curve(g, col)[0], 1) for y, g in t.groupby(t.exit.dt.year)}
    res["trades"] = len(t)
    (OUT / "book.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
