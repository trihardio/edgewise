"""Does the exchange's profit data add to nearness-to-high alone? Daily difference F2 minus HI-only, same eligible names; and with exposure to the tier removed. Diagnostic."""
from book import *
END = pd.Timestamp("2026-12-12"); m = load(END); f = facts(m, END); TIER = m["ret"].where(m["all"].shift(2).fillna(False).astype(bool)).mean(axis=1); C = {}
for nm, ks in (("F2", ["sue", "ep", "dist52"]), ("HI", ["dist52"])):
    s = score(m, f, ks, "all").where(f["sue"].notna() & f["ep"].notna()); C[nm] = run(m, s)[0].pct_change()
D = pd.DataFrame(C).dropna(); D["T"] = TIER; X = m["X"].pct_change()
for w, k in (("design", D.index < SEAL), ("sealed", D.index >= SEAL), ("all", D.index > D.index[0])):
    d = D[k]; x = d.F2 - d.HI; b = d.F2.cov(d["T"]) / d["T"].var(); a = d.F2 - b * d["T"]
    print(f"{w}: F2 minus HI-only {24500 * x.mean():+.1f}%/yr t {x.mean() / x.std() * len(x) ** .5:.2f} | corr {d.F2.corr(d.HI):.2f} | beta to tier {b:.2f}, alpha {24500 * a.mean():+.1f}%/yr t {a.mean() / a.std() * len(a) ** .5:.2f} | corr with IHSG {d.F2.corr(X.reindex(d.index)):.2f}")
