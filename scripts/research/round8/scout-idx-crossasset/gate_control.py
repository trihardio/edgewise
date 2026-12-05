"""Round 8 scout, design dates only (>= 2018-01-01, no warm-up before it). Counts and descriptive means, nothing tuned.
(1) 2x2: next-5-session basket return by commodity-above-own-SMA200 x basket-above-own-SMA200 (does the commodity add to the basket's own trend?)
(2) entry-day counts: first day of a new 250-session closing high per stock (>=20 sessions since the last), by year, and the share with the commodity above its SMA200 (bars dated <= D-1).
(3) IDX opens quality by year (share of sessions with open == previous close, or open==high==low==close) for liquid names."""
import json, numpy as np, pandas as pd
from pathlib import Path
import sys; sys.path.insert(0, str(Path(__file__).parent))
from lead_lag_design import ld, basket, asof_prior, BASK, START, END, C
PAIRS = [("coal","MTF=F"),("gold","GC=F"),("cpo","CPO=F"),("nickel","NICK.L"),("oilgas","BZ=F")]
print("== (1) 2x2, fwd5 = basket close(D)->close(D+5), signal bars <= D-1, every 5th date (phase 0)")
for b, tk in PAIRS:
    r, n = basket(BASK[b]); r = r.dropna(); D = r.index; cum = (1 + r).cumprod()
    own = (cum / cum.rolling(200).mean() - 1)
    px = ld(tk); cm = asof_prior((px / px.rolling(200).mean() - 1).dropna(), D, 1)
    fwd = pd.Series(cum.shift(-5).values / cum.values - 1, index=D)
    df = pd.DataFrame({"c": cm > 0, "o": own > 0, "f": fwd, "ok": cm.notna() & own.notna()}).dropna(); df = df[df.ok].iloc[::5]
    cells = {f"comm{'+' if c else '-'}/own{'+' if o else '-'}": (round(100*g.f.mean(), 2), len(g)) for (c, o), g in df.groupby(["c", "o"])}
    print(b, tk, cells)
print("== (2) new-250-session-high entry days per stock-year (2019-2026), share with commodity > SMA200")
for b, tk in [("coal","MTF=F"),("gold","GC=F"),("cpo","CPO=F"),("nickel","NICK.L"),("oilgas","BZ=F")]:
    px = ld(tk); cm = (px / px.rolling(200).mean() - 1).dropna()
    rows = []
    for t in BASK[b]:
        d = pd.read_csv(C/(t.replace(".","_")+".csv") if False else C/(t.replace("^","_").replace("=","_")+".csv"), index_col=0, parse_dates=True)
        d = d[(d.index >= START) & (d.index <= END) & (d["Volume"] > 0)]; c = d["Adj Close"]
        hi = c >= c.rolling(250).max(); ev = hi & ~hi.shift(1, fill_value=False).rolling(20).max().fillna(0).astype(bool)
        ev = ev[ev]; g = asof_prior(cm, ev.index, 1)
        for dt, gv in g.items():
            if pd.notna(gv): rows.append((t, dt.year, gv > 0))  # stale or missing commodity bar -> event left out
    e = pd.DataFrame(rows, columns=["t","y","gate"])
    yrs = e.groupby("y").agg(all=("gate","size"), gated=("gate","sum")).to_dict("index")
    tot, gt = len(e), int(e.gate.sum()); nyr = e.y.nunique()
    print(b, tk, f"stocks={len(BASK[b])} events={tot} gated={gt} per-year all={tot/nyr:.1f} gated={gt/nyr:.1f}", {int(k): (v['all'], int(v['gated'])) for k, v in yrs.items()})
print("== (3) IDX open quality by year (share open==prev close | open==high==low==close), mean of 6 liquid names")
rs = []
for t in ["BBCA.JK","BBRI.JK","BMRI.JK","ASII.JK","TLKM.JK","ADRO.JK"]:
    d = pd.read_csv(C/(t+".csv").replace(".JK.csv", ".JK.csv"), index_col=0, parse_dates=True) if False else pd.read_csv(C/(t.replace("^","_").replace("=","_")+".csv"), index_col=0, parse_dates=True)
    d = d[d.index >= START]; same = (d.Open == d.Close.shift(1)); flat = (d.Open == d.High) & (d.High == d.Low) & (d.Low == d.Close)
    rs.append(pd.DataFrame({"same": same.groupby(d.index.year).mean(), "flat": flat.groupby(d.index.year).mean()}))
m = sum(rs) / len(rs); print(m.round(3).T.to_dict())
