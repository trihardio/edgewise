"""Luck check of the cleaned Flow Book: the taker ranks cleaned of ANOTHER coin's price moves (columns shuffled inside the live coins), ten times; and the change by regime and coin; and the two forms on days the trend book was away."""
import io, contextlib, builtins
src = (Path := __import__("pathlib").Path)(__file__).with_name("f1.py").read_text().split("base = grid()")[0]; exec(src)
base = grid(); f0 = full(base); b = pn(f0); W = {}
def gain(T, z=slice("2022", None)): x = pn(full(T))[z]; y = b[z]; return x * y.std() / x.std() - y
rng = np.random.default_rng(2); keep = {k: A[k].copy() for k in MOM}; res = {}
for how in ("same window", "moves 3-28"): T = grid(how); e = gain(T); res[how] = e; W[how] = T; a = pn(T)["2022":]; c = pn(base)["2022":]; g = a * c.std() / a.std() - c; print(f"{how}: gain full book {e.mean()*36500:+.1f} t {tst(e):.1f}; grid without trend {g.mean()*36500:+.1f} t {tst(g):.1f}; grid with trend correlation {pn(TR)['2022':].corr(a):.2f} (as it is {pn(TR)['2022':].corr(c):.2f})", flush=True)
alive = P.c.notna().sum().to_numpy() > 60; ix = np.flatnonzero(alive); nl = []
for i in range(10):
    p = np.arange(len(alive)); p[ix] = rng.permutation(ix)
    for k in MOM: v = keep[k][:, p]; A[k] = np.where(np.isnan(keep[k]), np.nan, v)
    nl.append([gain(grid(h)).mean() * 36500 for h in ("same window",)][0]); print(round(nl[-1], 1), end=" ", flush=True)
print("\ncleaned of other coins' moves, gain: median", round(np.median(nl), 1), "max", round(max(nl), 1))
