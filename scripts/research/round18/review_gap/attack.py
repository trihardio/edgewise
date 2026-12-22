"""Attacks on the sealed (or design) book. Usage: attack.py <group> [mode]. Appends to out_attack_<mode>.txt"""
import json, sys
import numpy as np, pandas as pd, bt
grp = sys.argv[1]; mode = sys.argv[2] if len(sys.argv) > 2 else "sealed"; D = bt.Data(mode); L = []
def go(nm, **k):
    d, tr = bt.run(D, **k); e0 = k.get("eq0", 1e5); s = bt.summ(d, tr, e0)
    L.append(f"{nm:40} {s['yr']:+6.2f}%/yr dd {s['dd']:.2f}% green {s['green']:.0f}% | fund {s['fund']:.2f} gap {s['gap']:.2f} cost {s['cost']:.2f} | pairs {s['pairs']:.1f} crash {s['crash_yr']:.0f}/yr | " + " ".join(f"{str(y)[2:]}:{v:+.1f}" for y, v in bt.years(d, e0).items()))
    print(L[-1], flush=True); return d, tr
if grp == "base":
    d, tr = go("base")
    d.to_parquet(bt.H / f"cache/{mode}_base.parquet"); tr.to_csv(bt.H / f"cache/{mode}_base_trades.csv", index=False)
    go("2x cost", k=2.0); go("no crash exit", crash=False); go("no crash exit, 2x cost", crash=False, k=2.0); go("crash fill, no extra 0.35%", hair=0)
if grp == "late":
    go("crash exit 1 minute late", lag=2); go("crash exit 5 minutes late", lag=6); go("crash exit 15 minutes late", lag=16)
    go("crash exit worst price of minute", worst=True); go("perp first, spot 5 min later (ADL)", lag=6, lagp=1); go("spot first, perp 5 min later", lag=1, lagp=6)
if grp == "look":
    go("signals 1 hour older", siglag=1); go("signals 8 hours older", siglag=8); go("no crash exits 10-11 Oct 2025", black=("2025-10-10", "2025-10-11"))
    go("fr NOT known at stamp (24h older)", siglag=24); go("gap filter 0.1%", xgap=.001)
if grp == "liq":
    go("$20M+ a day on both legs", pvmin=2e7, svmin=2e7); go("$20M+, no crash exit", pvmin=2e7, svmin=2e7, crash=False); go("$5M+ on spot", svmin=5e6)
    thin = np.nanmedian(np.where(D.sv > 0, D.sv, np.nan), 0) < 5e6
    go("20 bps slippage where spot < $5M/day", slip=np.where(thin, 2e-3, D.slip)); go("5 bps slippage everywhere but majors", slip=np.where(D.slip > 5e-4, 5e-4, D.slip))
if grp == "coins":
    d, tr = bt.run(D); n = (tr.fund + tr.gap - tr.cost).groupby(tr.sym).sum().nlargest(5); print(n.round(0).to_dict()); go("without the 5 best coins " + ",".join(x[:-4] for x in n.index), skip=n.index)
    r = d.E.resample("D").last().pct_change().fillna(0); w = r.drop(r.nlargest(10).index); L.append(f"without the 10 best days: {((1 + w).prod() ** (365.25 / len(w)) - 1) * 100:+.2f}%/yr; they are {r.nlargest(10).sum() * 100:.2f}% of {r.sum() * 100:.2f}%: " + ", ".join(sorted(str(x)[:10] for x in r.nlargest(10).index))); print(L[-1])
    x = tr[tr.why == "crash"].gap.nlargest(10); L.append(f"10 best crash exits ${x.sum():.0f} of ${tr[tr.why == 'crash'].gap.sum():.0f} crash gap gain; worst crash fill gap {tr[tr.why == 'crash'].g_out.max():+.3f}; cap exits: worst price ratio {tr[tr.why == 'cap'].ratio.max():.2f}"); print(L[-1])
    L.append(f"mean gap at entry {tr.g_in.mean() * 1e4:+.2f} bp"); print(L[-1])
if grp == "rand":
    v = []
    for s in range(int(sys.argv[3]), int(sys.argv[4])):
        o = np.random.default_rng(s).choice(D.syms, len(D.syms) // 5, replace=False)
        x = [bt.years(bt.run(D, skip=o, crash=c)[0]) for c in (True, False)]; v.append([s, *x[0], *x[1]]); print(np.round(v[-1], 2), flush=True)
    L.append("drop a random 20% of coins: seed, years with crash exit, years without " + json.dumps(np.round(v, 2).tolist()))
if grp == "last":
    B = ("BROCCOLI714USDT",)
    go("BROCCOLI714 out", skip=B); go("BROCCOLI714 out, no crash exit", skip=B, crash=False); go("BROCCOLI714 out, crash 1 min late", skip=B, lag=2)
    go("BROCCOLI714 out, crash 5 min late", skip=B, lag=6); go("BROCCOLI714 out, crash 15 min late", skip=B, lag=16)
    go("slippage $100k (live books: 26.6 bp a pair)", slip=np.where(D.slip > 5e-4, 1.33e-3, D.slip)); go("slippage $10k (live books: 14.1 bp a pair)", slip=np.where(D.slip > 5e-4, 7.05e-4, D.slip))
if grp == "size":
    I = {x["symbol"]: x for x in json.load(open(bt.H / "cache/perp_info.json"))["symbols"]}; st = {}
    for s in D.syms:
        f = {z["filterType"]: z for z in I.get(s, {}).get("filters", [])}
        st[s] = (float(f["LOT_SIZE"]["stepSize"]) if f else 1.0, float(f["MIN_NOTIONAL"]["notional"]) if f else 5.0)
    for e in (1e3, 1e4, 1e5): go(f"account ${e:,.0f} with perp steps", eq0=e, steps=st)
with open(bt.H / f"out_attack_{mode}.txt", "a") as f: f.write("\n".join(L) + "\n")
