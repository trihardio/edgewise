"""Score the trade calls of six third-party research PDFs against what prices did.

Run:  .venv/bin/python scripts/research/call_scorecard.py > out.txt   (long output; read it in pieces)

Rules are written in vault/30-Research/2026-11-26 Scorecard of the reference reports' calls.md.
Prices: the Brief data's open/high/low/close are split-adjusted to today's share count (raw_close is the
unadjusted close). We rescale every price to the share basis of the publication date (x / f_pub, with
f = close / raw_close), which gives screen prices as quoted in the PDFs. No dividend adjustment exists
in this data (f only changes on splits), so levels are raw for dividends.
"""
from __future__ import annotations

import sys

import pandas as pd

from edgewise.research import stock

COST = 0.6  # % round trip: 0.40 fees + 2 x 10 bps slippage
END = pd.Timestamp("2026-11-25")


def mid(z):
    return (z[0] + z[1]) / 2


# stop: first CLOSE below `stop`; ranges in the PDFs use the upper end (the earlier trigger)
CALLS = [
    {"id": "A1 RAJA", "t": "RAJA", "pub": "2024-05-20", "zones": [(1420, 1425), (1360, 1360)], "stop": 1300, "tp1": 1560, "tp2": 1800, "hor": "2024-06-19", "hor_note": "30 days"},
    {"id": "A2 MEDC", "t": "MEDC", "pub": "2024-05-20", "zones": [(1415, 1450), (1300, 1340)], "stop": 1250, "tp1": 1680, "tp2": 2000, "hor": "2024-07-20", "hor_note": "2 months"},
    {"id": "A3 AGII", "t": "AGII", "pub": "2024-05-20", "zones": [(1670, 1680), (1550, 1600), (1470, 1470)], "stop": 1400, "tp1": 2170, "tp2": 2500, "hor": "2024-10-20", "hor_note": "5 months"},
    {"id": "A4 MAPA", "t": "MAPA", "pub": "2024-05-20", "zones": [(820, 830), (725, 730)], "stop": 700, "tp1": 920, "tp2": 1300, "stop_low": [690], "hor": "2024-08-20", "hor_note": "3 months"},
    {"id": "A5 GJTL", "t": "GJTL", "pub": "2024-05-20", "zones": [(1090, 1100), (990, 1000)], "stop": 890, "tp1": 1800, "tp2": 2000, "stop_low": [860], "hor": "2024-08-20", "hor_note": "3 months"},
    {"id": "B WIFI", "t": "WIFI", "pub": "2026-03-11", "zones": [(2140, 2240)], "stop": 1845, "tp1": 3430, "tp2": 4690, "hor": "2026-08-17", "hor_note": "17 Aug 2026 (TP2 date)", "tp1_by": "2026-06-11", "stop_alt": 1905, "confirm": 2420},
    {"id": "C1 BUMI", "t": "BUMI", "pub": "2026-10-12", "zones": [(170, 175)], "stop": 168, "tp1": 190, "tp2": None, "hor": "2026-11-02", "hor_note": "none stated; 21 days assumed"},
    {"id": "C2 DSSA", "t": "DSSA", "pub": "2026-10-12", "zones": [(1070, 1110), (1200, 1200)], "stop": 1065, "tp1": 1280, "tp2": None, "hor": "2026-11-02", "hor_note": "none stated; 21 days assumed"},
]


def load(ctx, t, pub):
    p = ctx.p
    d = pd.DataFrame({k: p[k][t] for k in ["open", "high", "low", "close", "raw_close"]})
    f = d.close / d.raw_close
    fp = f.loc[pd.Timestamp(pub)] if pd.Timestamp(pub) in f.index else f[f.index >= pd.Timestamp(pub)].iloc[0]
    out = d[["open", "high", "low", "close"]] / fp
    return out, f, fp


def sim(d, zones, stop, tp1, tp2, end, stop_mode="close", start=None):
    """Walk forward. Returns dict. Same-day conflicts: stop beats TP (conservative); fills beat exits (optimistic)."""
    end = pd.Timestamp(end)
    w = d[(d.index >= pd.Timestamp(start)) & (d.index <= end)]
    fills, ev = [], {"tp1": None, "tp2": None, "stop_close": None, "stop_touch": None}
    exit_ = None
    first_fill = None
    for dt, r in w.iterrows():
        if exit_ is None:
            for z in zones:
                if z not in [f[0] for f in fills] and r.low <= z[1] and r.high >= z[0]:
                    fills.append((z, dt, mid(z)))
                    first_fill = first_fill or dt
        if not fills:
            continue
        if ev["stop_close"] is None and r.close < stop:
            ev["stop_close"] = dt
        if ev["stop_touch"] is None and r.low <= stop:
            ev["stop_touch"] = dt
        if ev["tp1"] is None and r.high >= tp1:
            ev["tp1"] = dt
        if tp2 and ev["tp2"] is None and r.high >= tp2:
            ev["tp2"] = dt
        if exit_ is None:
            hit_stop = (r.close < stop) if stop_mode == "close" else (r.low <= stop)
            hit_tp = r.high >= tp1
            if hit_stop:
                px = r.close if stop_mode == "close" else min(r.open, stop)
                exit_ = ("stop", dt, px)
            elif hit_tp:
                exit_ = ("TP1", dt, max(r.open, tp1))
    if not fills:
        return {"filled": False}
    avg = sum(f[2] for f in fills) / len(fills)
    if exit_ is None:
        exit_ = ("open (marked)", w.index[-1], w.close.iloc[-1])
    seg = w[(w.index >= first_fill) & (w.index <= exit_[1])]
    gross = (exit_[2] / avg - 1) * 100
    return {
        "filled": True, "first_fill": first_fill, "fills": fills, "avg": avg, "event": exit_[0], "exit_date": exit_[1], "exit_px": exit_[2],
        "sessions": len(seg), "gross": gross, "net": gross - COST,
        "mfe": (seg.high.max() / avg - 1) * 100, "mae": (seg.low.min() / avg - 1) * 100, "ev": ev,
    }


def idx_ret(idx, a, b):
    ia, ib = idx.close.loc[:pd.Timestamp(a)].iloc[-1], idx.close.loc[:pd.Timestamp(b)].iloc[-1]
    return (ib / ia - 1) * 100


def dt(x):
    return "-" if x is None else str(pd.Timestamp(x).date())


def line(tag, r, idx):
    if not r["filled"]:
        return f"{tag}: never filled"
    ir = idx_ret(idx, r["first_fill"], r["exit_date"])
    z = ",".join(f"{f[0][0]}-{f[0][1]}@{dt(f[1])}" for f in r["fills"])
    return (f"{tag}: fills[{z}] avg {r['avg']:.1f} | {r['event']} {dt(r['exit_date'])} px {r['exit_px']:.1f} "
            f"{r['sessions']}s | gross {r['gross']:+.1f}% net {r['net']:+.1f}% | idx {ir:+.1f}% | net-idx {r['net']-ir:+.1f} "
            f"| MFE {r['mfe']:+.1f}% MAE {r['mae']:+.1f}%")


def main():
    ctx = stock.context()
    idx = ctx.index
    rows = []
    for c in CALLS:
        d, f, fp = load(ctx, c["t"], c["pub"])
        pubrow = d.loc[pd.Timestamp(c["pub"])]
        w_all = d[d.index >= pd.Timestamp(c["pub"])]
        splits = f[f.index >= pd.Timestamp(c["pub"])].round(6).nunique() - 1
        flat = int((w_all.high == w_all.low).sum())
        zero = int(((w_all[["open", "high", "low", "close"]] <= 0).any(axis=1)).sum())
        print(f"== {c['id']} pub {c['pub']} pubclose {pubrow.close:.0f} (adj f_pub={fp:.3f}; split-factor changes after pub: {splits}; flat bars {flat}; zero bars {zero}); horizon {c['hor_note']} -> {c['hor']}")
        res = {}
        for name, end in [("hor", c["hor"]), ("end", END)]:
            for mode in ["close", "touch"]:
                res[(name, mode)] = sim(d, c["zones"], c["stop"], c["tp1"], c["tp2"], end, mode, c["pub"])
        for name in ["hor", "end"]:
            print(line(f"  {name}/stop-close", res[(name, "close")], idx))
            print(line(f"  {name}/stop-touch", res[(name, "touch")], idx))
        r = res[("end", "close")]
        if r["filled"]:
            e = r["ev"]
            print(f"  events after fill: TP1 {dt(e['tp1'])} TP2 {dt(e['tp2'])} stop-close {dt(e['stop_close'])} stop-touch {dt(e['stop_touch'])}")
        if c.get("tp1_by") and r["filled"]:
            print(f"  TP1 by stated {c['tp1_by']}: {r['ev']['tp1'] is not None and r['ev']['tp1'] <= pd.Timestamp(c['tp1_by'])}")
        if c["id"].startswith("A"):
            print(line("  by 2024-06-10", sim(d, c["zones"], c["stop"], c["tp1"], c["tp2"], "2024-06-10", "close", c["pub"]), idx))
        nxt = w_all.index[1]
        print(line(f"  next-session entry (from {dt(nxt)}), hor/stop-close", sim(d, c["zones"], c["stop"], c["tp1"], c["tp2"], c["hor"], "close", nxt), idx))
        print(line("  next-session entry, end/stop-close", sim(d, c["zones"], c["stop"], c["tp1"], c["tp2"], END, "close", nxt), idx))
        if not res[("hor", "close")]["filled"]:
            alt = sim(d, [(pubrow.close, pubrow.close)], c["stop"], c["tp1"], c["tp2"], END, "close", c["pub"])
            print(line("  pub-close buy (end)", alt, idx))
        if c.get("stop_alt"):
            print(line(f"  end/stop-close alt stop {c['stop_alt']}", sim(d, c["zones"], c["stop_alt"], c["tp1"], c["tp2"], END, "close", c["pub"]), idx))
        if c.get("confirm"):
            conf = w_all[w_all.close > c["confirm"]]
            if len(conf):
                cd = conf.index[0]
                px = conf.close.iloc[0]
                alt = sim(d, [(px, px)], c["stop"], c["tp1"], c["tp2"], END, "close", cd)
                print(line(f"  buy on confirm close>{c['confirm']} ({dt(cd)} @ {px:.0f})", alt, idx))
            else:
                print(f"  confirmation close>{c['confirm']} never happened")
        for ast in c.get("stop_low", []):
            print(line(f"  end/stop-close with lower stop {ast}", sim(d, c["zones"], ast, c["tp1"], c["tp2"], END, "close", c["pub"]), idx))
        rows.append((c, res))
    print("== SUMMARY over filled calls (pub-day entry rule)")
    for key in [("hor", "close"), ("hor", "touch"), ("end", "close"), ("end", "touch")]:
        rs = [(c["id"], r[key]) for c, r in rows if r[key]["filled"]]
        nets = [r["net"] for _, r in rs]
        ixs = [idx_ret(idx, r["first_fill"], r["exit_date"]) for _, r in rs]
        ev = [r["event"] for _, r in rs]
        print(f"{key}: n={len(rs)} mean net {sum(nets)/len(nets):+.1f}% mean idx {sum(ixs)/len(ixs):+.1f}% mean net-idx {sum(n-i for n,i in zip(nets,ixs))/len(nets):+.1f} "
              f"net>0: {sum(n>0 for n in nets)} beat idx: {sum(n>i for n,i in zip(nets,ixs))} events { {e: ev.count(e) for e in set(ev)} }")

    # D: marks
    print("== D marks (data cut-off 2026-10-07, window 2026-10-08..2026-11-25)")
    for t, ref, lv in [("INOV", 137, {"sup118": 118, "risk100": 100, "base175": 175, "tp_band_lo": 176, "watch_lo": 135, "watch_hi": 142}),
                       ("VIVA", 42, {"sup41": 41, "main35": 35, "res45": 45, "bull63": 63})]:
        d, f, fp = load(ctx, t, "2026-10-07")
        w = d[d.index > pd.Timestamp("2026-10-07")]
        last = d.close.iloc[-1]
        print(f"{t}: close 2026-10-07 {d.close.loc['2026-10-07']:.0f}; last {last:.0f} ({dt(d.index[-1])}); vs ref {ref}: {(last/ref-1)*100:+.1f}%; "
              f"min low {w.low.min():.0f} on {dt(w.low.idxmin())}; max high {w.high.max():.0f} on {dt(w.high.idxmax())}; min close {w.close.min():.0f}; max close {w.close.max():.0f}; idx {idx_ret(idx,'2026-10-07',END):+.1f}%; split factor changes {f[f.index>='2026-10-07'].round(6).nunique()-1}; flat bars {int((w.high==w.low).sum())}")
        for k, v in lv.items():
            below = w[w.close < v]
            touch_dn = w[w.low <= v]
            touch_up = w[w.high >= v]
            print(f"   level {k}={v}: first close below {dt(below.index[0]) if len(below) else '-'}; first low<=: {dt(touch_dn.index[0]) if len(touch_dn) else '-'}; first high>=: {dt(touch_up.index[0]) if len(touch_up) else '-'}; closes below: {int((w.close<v).sum())}/{len(w)}")


def macro():
    import yfinance as yf

    def h(sym, a, b):
        return yf.Ticker(sym).history(start=a, end=b, auto_adjust=False)

    print("== MACRO (yfinance front-month futures; continuous series jump at each roll)")
    br = h("BZ=F", "2024-05-01", "2026-11-26")
    w = br.loc["2024-05-20":"2024-06-04"]
    print(f"Brent: close 2024-05-20 {br.Close.loc['2024-05-20'].iloc[0] if False else br.Close.loc[br.index.strftime('%Y-%m-%d')=='2024-05-20'].iloc[0]:.2f}; "
          f"20May-4Jun max high {w.High.max():.2f} on {dt(w.High.idxmax())}; min low {w.Low.min():.2f} on {dt(w.Low.idxmin())}; "
          f"close 4Jun {br.Close.loc[br.index.strftime('%Y-%m-%d')=='2024-06-04'].iloc[0]:.2f}; touched <=82.78: {bool((w.Low<=82.78).any())}; "
          f"first high>=91.29 after pub: {dt(br.loc['2024-05-20':].High[br.loc['2024-05-20':].High>=91.29].index.min()) if (br.loc['2024-05-20':].High>=91.29).any() else 'never'}; "
          f"max high to 2026-11-25 {br.loc['2024-05-20':].High.max():.2f} on {dt(br.loc['2024-05-20':].High.idxmax())}; last {br.Close.iloc[-1]:.2f} ({dt(br.index[-1])})")
    ng = h("NG=F", "2024-05-01", "2026-11-26")
    a = ng.loc["2024-05-20":"2024-08-31"]
    print(f"NatGas: close 2024-05-20 {ng.Close.loc[ng.index.strftime('%Y-%m-%d')=='2024-05-20'].iloc[0]:.3f}; 20May-31Aug min low {a.Low.min():.3f} on {dt(a.Low.idxmin())}; max high {a.High.max():.3f} on {dt(a.High.idxmax())}; "
          f"close 30Aug {a.Close.iloc[-1]:.3f}; first high>=3.8 after pub: {dt(ng.loc['2024-05-20':].High[ng.loc['2024-05-20':].High>=3.8].index.min()) if (ng.loc['2024-05-20':].High>=3.8).any() else 'never'}; "
          f"max high to end {ng.loc['2024-05-20':].High.max():.3f} on {dt(ng.loc['2024-05-20':].High.idxmax())}")


if __name__ == "__main__":
    sys.exit(main() or (macro() if "--macro" in sys.argv else 0))
