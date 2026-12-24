"""The lab's own engine, untouched, with only the start day of its 'every fifth session' moved by 0 to 4 sessions. Nothing is written to the lab's folder."""
import sys, pathlib; ME = pathlib.Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(ME.parent / "idx_fast_strength"))
import final as Z, c2; from final import *
OUT = pathlib.Path(__file__).resolve().parent / "data"; ex = lambda r: (r - bl.reindex(r.index)).mean() / r.std() * 243 ** .5; A = 0.
daily = {c2.nm(v): None for v in c2.GRID if v[-1] == "d"}; T0 = None
nc = [x for x in G if x[1] == "none"]; line("Vote Book", r0, None, True); line("Plus as claimed", Q(np.load(Z.D / "W_plus.npy"))["2011":], r0, True); line("clocks only", Q(plus(WF, G_=[x for x in G if x[0] == 0]))["2011":], r0)
for ph in range(5):
    c2.week = ((np.arange(T) - at("2010-01-04")) % 5 == ph)[:, None]; o = {}
    for v in c2.GRID:
        n = c2.nm(v)
        if v[-1] == "d" and daily[n] is not None: o[n] = daily[n]; continue
        o[n] = run([c2.sl(v)], start="2006-06-01", rate=KW["rate"]).astype("float32")
        if v[-1] == "d": daily[n] = o[n]
    pk = pick(pd.DataFrame(o).astype("float64")); V = c2.votes(pk); F_ = targets(V); A = A + F_ / 5; wk = np.mean([str(x).endswith("w") for q in pk.values() for x in q])
    line(f"phase {ph}: fast alone (weekly voters {wk:.0%})", Q(F_)["2011":], r0); r = Q(plus(F_))["2011":]; line(f"phase {ph}: Plus", r, r0, True); r.to_csv(OUT / f"labphase_{ph}.csv"); line(f"phase {ph}: Plus, no clocks", Q(plus(F_, G_=nc))["2011":], r0)
W = plus(np.asarray(A, "float32")); np.save(OUT / "lab_W_avg.npy", W); r = Q(W)["2011":]; r.to_csv(OUT / "labphase_avg.csv"); line("five start days averaged: fast alone", Q(np.asarray(A, "float32"))["2011":], r0, True); line("five start days averaged: Plus", r, r0, True); line("  at 2x costs", Q(W, k=2.)["2011":], Q(W0, k=2.)["2011":])
