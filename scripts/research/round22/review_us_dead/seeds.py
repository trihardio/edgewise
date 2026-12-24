"""Filing Drift, corrected against uncorrected, with the luck of a refit taken out: three separate refits (3 seeds each) of every table, and one fit of all nine seeds. Then the final accounts from the nine-seed fit.
tables: lab = the paper book's own table and labels; old = the same rows with real fills in the labels; new = dead companies in. facts: full, or drop = without the two that show the price source.
-> data/seeds.csv, data/run_final.npz, returns_filing_drift_*_dead_in.csv"""
from fdlib import *; from collections import defaultdict
rows, out, keep = [], {}, {}
def rec(tab_, facts, fit, o): [rows.append(dict(table=tab_, facts=facts, fit=fit, book=k, **{a: b for a, b in stats(v).items() if a != "years"})) for k, v in o.items()]
def nine(mode, facts):
    f = W / f"grand9_{mode}_{facts}.npy"
    if f.exists(): return np.load(f)
    a = pd.read_parquet(W / f"E_{mode}.parquet", columns=["a"]).a.values; r = []
    for h in (10, 21, 42): S = [np.load(W / f"sc_{mode}_{facts}_{h}{s}.npz") for s in SF if (W / f"sc_{mode}_{facts}_{h}{s}.npz").exists()]; r += [rel(np.mean([s[k] for s in S], 0), a) for k in S[0].files]
    r = np.stack(r); g = rel(np.where(np.isfinite(r).all(0), r.sum(0), np.nan), a); np.save(f, g); return g
SF = ("", "_s4", "_s7"); R = None; last = None
for mode, facts in (("lab", "full"), ("old", "full"), ("new", "full"), ("new", "drop")):
    if mode != last and not (last == "lab" and mode == "old"): del R; R = paths(mode)
    last = mode
    for s in SF:
        if mode == "lab" and s == "": g = G0[:NL]
        elif all((W / f"sc_{mode}_{facts}_{h}{s}.npz").exists() for h in (10, 21, 42)): g = grand(mode, facts, s)
        else: print("missing", mode, facts, s); continue
        o, _, ch = books(R, table(mode, g), f"{mode} {facts} seeds{s or '_s1'}", quiet=True); rec(mode, facts, s or "_s1", o)
    if mode == "lab": continue
    E = table(mode, nine(mode, facts)); o, TR, ch = books(R, E, f"nine seeds, {mode} {facts}", out=out); rec(mode, facts, "nine", o); print("   limits chosen", ch); keep[(mode, facts)] = o
    if (mode, facts) == ("new", "drop"):
        books(R, E, "nine seeds, dead in, 2x costs", cost=2., out=out); e = pd.read_parquet(W / "E_new.parquet", columns=["src", "end", "snap"]); dead = np.r_[e.end.values > 0, np.zeros(len(E["j"]) - len(e), bool)]
        for l, nm in ((99, "as on paper"), (3, "fresh")): k, x = TR[l]; m = yr[E["i"][k]] >= 2016; k, x = k[m], x[m]; q = dead[k]; print(f"simple form {nm}: {len(x)} purchases, dead {q.mean():.2f}; living {100 * x[~q].mean():+.1f}% each, dead {100 * x[q].mean():+.1f}%; win {(x > 0).mean():.2f}")
t = pd.DataFrame(rows); t.to_csv(W / "seeds.csv", index=False); p = t[t.fit != "nine"].groupby(["table", "facts", "book"], sort=False).agg(cagr=("cagr", "mean"), lo=("cagr", "min"), hi=("cagr", "max"), sharpe=("sharpe", "mean"), sx=("sx", "mean"), dd=("dd", "mean"), n=("cagr", "size")).round(2); print(p.to_string())
print("nine seeds, difference dead in less old table, same days"); [diff(k, keep[("new", "drop")][k], keep[("old", "full")][k]) for k in ("paper", "paper_hedged", "fresh", "fresh_hedged")]
m = yr >= 2016; [pd.DataFrame(dict(date=days[m], ret=keep[("new", "drop")][k][m])).to_csv(ME / f"returns_filing_drift_{k}_dead_in.csv", index=False) for k in ("paper", "paper_hedged", "fresh", "fresh_hedged")]
for k in ("paper", "paper_hedged", "fresh", "fresh_hedged"): r = keep[("new", "drop")][k][m]; d = pd.Series(r, pd.to_datetime(days[m])); print(k, "green days %.2f weeks %.2f months %.2f" % ((d[d != 0] > 0).mean(), (d.resample("W").sum() > 0).mean(), (d.resample("ME").sum() > 0).mean()))
np.savez(W / "run_final.npz", **out)
