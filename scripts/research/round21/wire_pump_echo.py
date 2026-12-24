"""Pump Echo for the paper account: the settled days its model learns from, and the check against the reviewer.

`python wire_pump_echo.py` writes config/round21/pump_echo.json and tests/fixtures/round21/pump_echo.json from the reviewer's corrected data
(all petrol quotes), replays the module's own functions over the reviewer's 176 days, and prints what the live differences cost.
"""

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(R / "src"), str(R / "scripts/research/round21/review_wildcard")]
import check as rv

from lemma.forwardtest import pump_echo as pe

DAYS = pd.date_range("2026-07-01", "2026-12-23")


def replay(a, W, limit, fees="reviewer", days=DAYS, keep=False):
    """The module's bets() over the reviewer's lines. `limit(row) -> contracts` is 1% of an hour here."""
    acc = {(h, e): pe.EQUITY0 / 10 for h in rv.HRS for e in pe.EDGES}
    eq, out, kept, stake = pe.EQUITY0, [], [], []
    by = {k: g for k, g in a.groupby(["day", "h"])}
    for d in days:
        pnl, used = 0.0, 0.0
        for (h, e), equity in acc.items():
            if (d, h) not in by:
                continue
            lines = [{"t": r.t, "bid": r.bid, "ask": r.ask, "P": r.P, "max_yes": limit(r), "max_no": limit(r)} for r in by[d, h].itertuples()]
            won, got = dict(zip(by[d, h].t, by[d, h].y, strict=True)), pe.bets(lines, e, equity)
            gain = 0.0
            for b in got:
                back = won[b["t"]] if b["side"] == "yes" else 1 - won[b["t"]]
                cost = pe.paid(b["n"], b["p"])[0] if fees == "kalshi" else b["n"] * (b["p"] + pe.fee(b["p"])) + 0.001
                gain += b["n"] * back - cost
                used += cost
            if keep:
                kept.append({"day": f"{d:%Y-%m-%d}", "h": h, "edge": e, "equity": equity, "bets": [[b["t"], b["side"], b["n"]] for b in got]})
            acc[h, e] += gain
            pnl += gain
        out.append(pnl / eq)
        stake.append(used)
        eq += pnl
    return pd.Series(out, index=days), pd.Series(stake, index=days), kept


def main():
    m, q = rv.load()
    q = pd.concat([q, rv.extra()]).drop_duplicates(["t", "ts"])
    a, W = rv.predict(rv.lines(m, q))
    e = rv.echo(m)
    prints = {s: {f"{r.day:%Y-%m-%d}": r.x for r in g.itertuples() if r.x == r.x} for s, g in e.groupby("s")}
    rows: dict = {}
    for (d, h), g in a[a.s == pe.PETROL].groupby(["day", "h"]):
        rows.setdefault(f"{d:%Y-%m-%d}", {})[str(h)] = [[int(v) if v == int(v) else v, int(y)] for v, y in
                                                          zip((100 * (g.bid + g.ask)).round(4), g.y, strict=True)]
    last = W.groupby("h").day.max()
    cfg = {"last": f"{m.day.max():%Y-%m-%d}", "refit": {str(h): f"{d:%Y-%m-%d}" for h, d in last.items()}, "prints": prints, "rows": rows}
    pe.CONFIG.write_text(json.dumps(cfg, separators=(",", ":")), encoding="utf-8")
    pe.config.cache_clear()
    print("config", pe.CONFIG.stat().st_size, "bytes, last", cfg["last"], "refits", cfg["refit"])

    for h, d in last.items():
        mine, his = pe.weights(int(h), f"{d:%Y-%m-%d}", prints[pe.PETROL], rows), W[(W.h == h) & (W.day == d)][["a", "b", "c"]].to_numpy()[0]
        print("weights", h, np.round(mine, 4), "largest gap to the reviewer", f"{abs(mine - his).max():.1e}")
    gap = max(abs(pe.echoes(prints[s]).reindex(g.day).to_numpy() - g.u.to_numpy())[g.u.notna()].max() for s, g in e.groupby("s"))
    print("last-move figure, largest gap", f"{gap:.1e}")

    a = a[a.P.notna() & (a.day >= DAYS[0])]
    past = q[["t", "ts", "vol"]].rename(columns={"vol": "pvol"})
    a = a.merge(past, on=["t", "ts"], how="left").fillna({"pvol": 0.0})
    his = pd.read_csv(R / "scripts/research/round21/review_wildcard/returns_all_quotes.csv", index_col=0, parse_dates=True).ret
    runs = {"as reviewed": (lambda r: 0.01 * r.nvol, "reviewer"), "Kalshi's exact fee": (lambda r: 0.01 * r.nvol, "kalshi"),
            "1% of the past hour, exact fee (live)": (lambda r: 0.01 * r.pvol, "kalshi")}
    for tag, (limit, fees) in runs.items():
        r, stake, kept = replay(a, W, limit, fees, keep=tag == "as reviewed")
        rv.stat(r, tag)
        print(f"   largest daily gap to the reviewer {abs(r - his).max():.1e}; staked a day: mean ${stake.mean():.0f}, median ${stake.median():.0f}, max ${stake.max():.0f}")
        if kept:
            first = kept
    for start in (20_000, 100_000, 1_000_000):  # what the rule itself could take
        pe.EQUITY0, old = float(start), pe.EQUITY0
        r, stake, _ = replay(a, W, runs["1% of the past hour, exact fee (live)"][0], "kalshi")
        pnl = (1 + r).cumprod().iloc[-1] * start - start
        print(f"   start ${start:,}: staked a day median ${stake.median():.0f}, mean ${stake.mean():.0f}; profit a day ${pnl / len(DAYS):.0f}")
        pe.EQUITY0 = old

    some = {"2026-07-14", "2026-09-09", "2026-10-20", "2026-11-18", "2026-12-08", "2026-12-23"}
    pick = a[a.day.isin(pd.to_datetime(sorted(some)))]
    lines = [[f"{r.day:%Y-%m-%d}", r.h, r.t, r.bid, r.ask, round(r.P, 9), r.nvol] for r in pick.itertuples()]
    back = {str(h): [float(x) for x in W[(W.h == h)][["a", "b", "c"]].to_numpy()[-2]] for h in rv.HRS}
    before = {str(h): f"{W[W.h == h].day.iloc[-2]:%Y-%m-%d}" for h in rv.HRS}
    now_ = {str(h): [float(x) for x in W[(W.h == h)][["a", "b", "c"]].to_numpy()[-1]] for h in rv.HRS}
    u = {s: {f"{r.day:%Y-%m-%d}": r.u for r in g.dropna(subset="u").tail(60).itertuples()} for s, g in e.groupby("s")}
    fx = {"lines": lines, "bets": [k for k in first if k["day"] in some], "weights": now_, "weights_before": back, "refit_before": before, "u": u}
    p = R / "tests/fixtures/round21/pump_echo.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(fx, separators=(",", ":")), encoding="utf-8")
    print("fixture", p.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
