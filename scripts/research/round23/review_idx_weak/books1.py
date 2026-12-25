"""Three live books with and without the flag, in the round 19/20 reviewers' simulators. Mine: flag table, twins, sales of flagged holdings in Events and Opener (the lab's harness never sold there), sales at the day's average price for Rescue.
books1.py <rescue|events|opener> <old|new> <twins>  -> data/bk_<book>_<table>.parquet"""
import sys, pathlib, json, ctypes, subprocess, time, warnings; sys.dont_write_bytecode = True; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
W = pathlib.Path(__file__).resolve().parent; RR = W.parents[1]; b, tab, K = sys.argv[1], sys.argv[2], int(sys.argv[3])
ROOT = RR if tab == "old" else RR / "round22/idx_dead/data/mirror/new/scripts/research"; V = ROOT / "round21/vetoes"; sys.path.insert(0, str(V))
src = (V / "idx_books.py").read_text(encoding="utf-8").split("if __name__")[0]
for a, c in (('START = "2020-12-30"', 'START = "2019-07-01"'), ("if y >= 2021", "if y >= 2019"), ('>= pd.Timestamp("2021-01-01")]', '>= pd.Timestamp("2019-07-01")]')): assert src.count(a) == 1, a; src = src.replace(a, c)
G = {"__file__": str(V / "idx_books.py"), "__name__": "books"}; exec(compile(src, "idx_books.py", "exec"), G); days, names, f0 = G["BOOKS"][b](); days = pd.DatetimeIndex(days); names = [str(c)[-4:] for c in names]
XM = {"m": None}
def patch(mod, a, c):
    s = sys.modules[mod]; t = pathlib.Path(s.__file__).read_text(encoding="utf-8"); fn = "def book(" if mod == "idx" else "def run("; assert t.count(a) == 1, a; t = t.replace(a, c); i = t.index(fn); j = t.find("\ndef ", i + 5); s.__dict__["XM"] = XM; exec(compile(t[i:j], s.__file__, "exec"), s.__dict__)
if b == "events": patch("idx", 'if i-p["i"]>=hold[p["k"]]-1', 'if (XM["m"] is not None and XM["m"][i,j]) or i-p["i"]>=hold[p["k"]]-1')
if b == "opener": patch("core", "got += 1; e = x", 'got += 1; e = x if XM["m"] is None else next((t for t in range(b + 1, min(x, len(DAYS))) if XM["m"][t - 1, j]), x)')
def f(M=None, ex=True, cost=1.):
    XM["m"] = M if ex else None; return f0(M, ex, cost=cost)
al = lambda F: F.reindex(columns=names, fill_value=False).reindex(days, method="ffill", fill_value=False).to_numpy(bool)
import flag as X                                    # builds the report table again (3 s)
M, w = X.flags(X.w); mk = lambda m: al(pd.DataFrame(m, X.ix, X.codes)); v = mk(M)
sys.path.insert(0, str(RR / "round23/idx_weak")); import eyflag as E; L = pd.read_parquet(E.ME / "data/ey.parquet"); lab = E.vote(L, days, names)
P = {int(y): q for y, q in json.load(open(RR / "round21/vetoes/data/roll_picks.json")).items()}; live = np.zeros_like(v)
for y, q in P.items():
    for x in q: k, n = (x.split(" ") + [None])[:2]; m = G["mask"](days, names, [k], G["F"], n=int(n) if n else None); live[days.year == y] |= m[days.year == y]
def twin(rng):
    g = w[(w.v20 >= 1.5e9) & w.r.notna()]; t, r, j = g.t.to_numpy(), g.r.to_numpy(), g.j.to_numpy(); m = np.zeros(M.shape, np.int8); nx = w.groupby("j").t.shift(-1).reindex(g.index).fillna(len(X.ix)).astype(int).to_numpy()
    for i in np.flatnonzero(r <= .3):
        o = np.flatnonzero((abs(t - t[i]) <= 5) & (r > .3))
        if not len(o): continue
        h = 60 if r[i] <= .1 else 40 if r[i] <= .2 else 0; m[t[i]:min(t[i] + h, nx[i]), j[o[rng.integers(len(o))]]] = 1
    return mk(m > 0)
t0 = time.time(); R = {"base": f(), "base2": f(cost=2.)}; print(b, tab, len(days), "sessions", len(names), "names", f"{(time.time() - t0) / 2:.1f}s a run", flush=True)
R |= {"flag": f(v), "flag nosell": f(v, False), "flag2": f(v, cost=2.), "flag late1": f(mk(np.vstack([M[:1] * False, M[:-1]]))), "lab flag nosell": f(lab, False), "lab flag": f(lab), "live": f(live), "live+flag": f(live | v)}
for c, h in ((.1, 60), (.1, 140), (.2, 40), (.2, 20), (.2, 60), (.2, 140), (.3, 40), (.3, 60)): R[f"{c}|{h}"] = f(mk(X.flags(X.w, 1, (c,), (h,), rank=w.r)[0]))
loss = w.assign(r=np.where(w.ey < 0, 0., 1.)); R["any loss, 60"] = f(mk(X.flags(X.w, 1, (.5,), (60,), rank=loss.r.where(w.r.notna()))[0]))
rng = np.random.default_rng(23)
for k in range(K): R[f"twin{k}"] = f(twin(rng))
if b == "rescue":                                   # queued sales at the day's average price in 2020-24
    import book as BK; o = pd.read_parquet(RR / "round22/idx_dead/data/official.parquet", columns=["date", "code", "volume", "value", "low", "high"]); o["date"] = pd.to_datetime(o.date); o = o[(o.volume > 0) & (o.date < "2025")].drop_duplicates(["date", "code"]); o["vw"] = o.value / o.volume; k = o.vw.between(o.low * .999, o.high * 1.001); print("average price inside the day's range", round(k.mean(), 4)); vw = o[k].pivot(index="date", columns="code", values="vw").reindex(index=days, columns=names).to_numpy(np.float32)
    c = (BK.ME / "sim.c").read_text(); a = "px=A(O)*r; px=px-cm*tick(px); if(impact>0)"; assert c.count(a) == 1; c = c.replace(a, "px=A(SO)*r; px=px-cm*tick(px); if(impact>0)").replace("#define A(x)", "static const float*SO; void setso(const float*x){SO=x;}\n#define A(x)", 1); cf = W / f"data/sim_{tab}.c"; cf.write_text(c); so = W / f"data/sim_{tab}.so"; subprocess.run(["cc", "-O2", "-shared", "-fPIC", "-o", str(so), str(cf), "-lm"], check=True)
    D = next(c.cell_contents for c in f0.__closure__ if isinstance(c.cell_contents, dict) and "listed" in c.cell_contents); SO = np.where(np.isfinite(vw), vw * D["C"] / D["RC"], D["O"]).astype(np.float32); lib = ctypes.CDLL(str(so)); lib.setso(SO.ctypes.data_as(ctypes.c_void_p)); 
    q = (days >= "2020-01-01") & (days < "2025-01-01"); z = (D["O"] / SO - 1)[q]; print("open over average, 2020-24, mean %", round(100 * float(np.nanmean(np.where(np.isfinite(vw[q]), z, np.nan))), 2)); sm = sys.modules["stress"]; sm.run.__globals__["lib"] = lib
    R |= {"base avg": f(), "flag avg": f(v), "base avg2": f(cost=2.), "flag avg2": f(v, cost=2.)}
R = pd.DataFrame(R)["2019-07-01":"2026-12-21"].fillna(0); R.to_parquet(W / f"data/bk_{b}_{tab}.parquet")
def st(r): e = (1 + r).cumprod(); return 100 * (e.iloc[-1] ** (242 / len(r)) - 1), r.mean() / r.std() * 242 ** .5, -100 * (e / np.maximum(e.cummax(), 1) - 1).min()
for a, c in (("flag", "base"), ("flag nosell", "base"), ("lab flag nosell", "base"), ("lab flag", "base"), ("flag2", "base2"), ("flag late1", "base"), ("live+flag", "live")) + ((("flag avg", "base avg"), ("flag avg2", "base avg2")) if b == "rescue" else ()) + tuple((x, "base") for x in R if "|" in x or "loss" in x):
    y0 = "2021" if "live" in a else "2019"; r, q = R[a][y0:], R[c][y0:]; d = r - q; print(f"{a:16s} {st(q)[0]:.1f} to {st(r)[0]:.1f} Sh {st(q)[1]:.2f} to {st(r)[1]:.2f} fall {st(q)[2]:.0f} to {st(r)[2]:.0f} t {d.mean() / d.std() * len(d) ** .5:+.1f} |", " ".join(f"{100 * u:+.1f}" for u in d.groupby(d.index.year).sum()), flush=True)
if K: t = np.array([st(R[f"twin{k}"]) for k in range(K)]); z = st(R["flag"]); print("twins mean", t.mean(0).round(2), "best", t[:, 0].max().round(1), t[:, 1].max().round(2), "beats", (t[:, 0] < z[0]).mean().round(2), (t[:, 1] < z[1]).mean().round(2))
