"""trials.csv from every result file, and the seasons behind the final book."""
import subprocess, sys; from final import *
T_ = ["b1", "b2", "b3", "g1_1", "g1_3", "g1_12", "evbook", "control", "slots", "short_ev", "mixes", "timer", "idle"]; subprocess.run([sys.executable, str(ME / "logtr.py")] + [str(D / f"{x}.txt") for x in T_], check=True)
o = ME / "trials.csv"; L_ = o.read_text().splitlines(); L_ = [x for x in L_ if not x.startswith(("roll,", "final,", "evm,", "ic,"))]
g = pd.read_csv(D / "grid_info.csv"); L_ += [f"roll,{r.name_},{r.cagr},{r.sharpe},{r.dd},," for r in g.rename(columns={"name": "name_"}).itertuples()]
z = np.load(D / "final_grid.npz"); L_ += [f"final,grand {n},{st(r, d0)['cagr']:.1f},{st(r, d0)['sh']:.2f},{st(r, d0)['dd']:.0f},," for n, r in zip(z["names"], z["G"])]
for f_ in ("evm", "evm2_10", "evm2_21", "evm2_42"):
    for x in (D / f"{f_}.txt").read_text().splitlines():
        if " top1 " in x: L_.append(f"evm,{f_} {' '.join(x.split()[:4])} best 1% mean {x.split('mean')[1].split()[0]}% t {x.split(' t ')[1].split()[0]},,,,,")
for x in pd.read_csv(D / "icdev.csv").itertuples(): L_.append(f"ic,{x.f} fifths 2012-19 hi {x.hi} lo {x.lo},,,,,{x.t}")
o.write_text("\n".join(L_) + "\n"); print("trials", len(L_) - 1)
k = picks(GR, "50-300m", .98); r, inv, tr = book(k, GR, 21, 20, idle=tbill()); t = pd.DataFrame(dict(d=[days[a[q[0]]] for q in tr], g=[q[3] for q in tr])); t = t[t.d >= np.datetime64("2016-01-01")]; q = t.groupby(t.d.values.astype("datetime64[M]").astype(int) // 3).g.agg(["mean", "size"]); print("quarters", len(q), "up", int((q["mean"] > 0).sum()), "t over quarters", (q["mean"].mean() / q["mean"].std() * len(q) ** .5).round(1), "filing days", t.d.nunique(), "trades", len(t)); print("invested share", inv[d0:].mean().round(2), "peak", inv[d0:].max().round(2))
