"""Every version run as tranches started on different days (no luck from the rebalance date), then the yearly choice.  pool2.py sg|au"""
import sys, numpy as np, pandas as pd, warnings
from feat import *; from learn import scores, picks, ybyy
from book import book, stats
warnings.filterwarnings("ignore"); m = sys.argv[1]; Y0 = {"sg": 2001, "au": 2000, "hk": 2010, "my": 2005}[m]; A = load(m); dt = pd.DatetimeIndex(A["dates"]); T = len(dt); dd, L = dead(A["c"]); C = ff(A["c"]); can = A["can"]; s0 = np.searchsorted(dt, pd.Timestamp(f"{Y0}-01-01")); yr = np.asarray(dt.year)
MIN = {"sg": ((3e4, .03), (1e5, .05), (3e5, .05)), "au": ((2e5, .05), (1e6, .05), (5e6, .2)), "hk": ((1e6, 0), (5e6, 0), (2e7, 0)), "my": ((1e5, .1), (3e5, .1), (1e6, .1))}[m]; f = D / f"{m}_pool2.parquet"; G = {}
if not f.exists() or "again" in sys.argv:
    for step, offs in ((20, (0, 10)), (40, (0, 10, 20, 30))):
        for off in offs:
            days = np.arange(260 + off, T - 2, step); F = facts(A, days, m); R = forward(A, days, dd, L); y = yr[days]
            for mn, px in MIN:
                ok = (F["traded60"] > .85) & (F["value"] > mn) & can[days] & (A["raw"][days] >= px); ok &= A["known"][days] if "known" in A else True; lr = np.zeros(T)
                for i in range(len(days)): u = ok[i]; a = days[i] + 1; b = days[i + 1] + 1 if i + 1 < len(days) else T - 1; p = C[a:b + 1, u] / C[a, u]; e = np.nanmean(p, 1); lr[a + 1:b + 1] = np.nan_to_num(e[1:] / e[:-1] - 1)
                ix = np.cumprod(1 + lr); g = ix > pd.Series(ix).rolling(200, 1).mean().to_numpy(); G.setdefault(f"list {step} {mn:.0f}", []).append(lr)
                for kind in ("rank", "ret"):
                    S, W = scores(F, np.where(ok, R, np.nan), ok & np.isfinite(R), y, Y0, kind); S = np.where(ok, S, np.nan)
                    for gg in (g, None):
                        P = picks(S, days, 20, 2.5, gg)
                        for x in (1, 2): r, tn, _ = book(C, can, x * A["buy"], x * A["sell"], P, dd, L, s0); G.setdefault(f"{step} {mn:.0f} {kind} {'gate' if gg is not None else 'always'}{' 2xcost' if x == 2 else ''}", []).append(r)
        print("done", step, flush=True)
    G = pd.DataFrame({k: np.mean(v, 0) for k, v in G.items()}, index=dt).astype("float32"); G.to_parquet(f); open(D / "trials_count.txt", "a").write(f"pool2 {m} 24\n")
G = pd.read_parquet(f); V = [c for c in G if not c.startswith("list") and "2x" not in c]
def line(tag, r):
    r = r[r.index.year >= Y0]; q = stats(r); w = r.groupby(r.index.to_period("M")).apply(lambda x: np.prod(1 + x) - 1); n = len(np.unique(r.index.year)); th = np.array_split(np.unique(r.index.year), 3)
    print(f"{tag:26s} cagr {q['cagr']:5.1f} sh {q['sharpe']:4.2f} monthly sh {np.sqrt(12) * w.mean() / w.std():4.2f} dd {q['dd']:3.0f} thirds", [round(stats(r[np.isin(r.index.year, t)])["cagr"], 1) for t in th], flush=True)
for c in V: line(c, G[c])
for c in G: 
    if c.startswith("list 20"): line(c, G[c])
for lab, U in (("all", V), ("only the busier names", [v for v in V if f" {MIN[0][0]:.0f} " not in v]), ("busiest only", [v for v in V if f" {MIN[2][0]:.0f} " in v])):
    a = Y0 + 2; ch, c2 = pd.Series(0.0, index=dt), pd.Series(0.0, index=dt); why = {}
    for Y in range(a, yr.max() + 1): p = G[U][(yr >= Y0) & (yr < Y)]; b = (p.mean() / p.std()).idxmax(); why[Y] = b; ch[yr == Y] = G[b][yr == Y]; c2[yr == Y] = G[b + " 2xcost"][yr == Y]
    z = ch[yr >= a]; line(f"CHAIN {lab}", z); line("   at double cost", c2[yr >= a]); print("  years", ybyy(z.to_numpy(), z.index).round(0).astype(int).to_dict()); print("  choices", why[a], "|", list(dict.fromkeys(why.values())), "gate", sum("gate" in x for x in why.values()), "of", len(why)); z.rename("ret").rename_axis("date").to_csv(D / f"chain_{m}_{lab.split()[0]}.csv")
