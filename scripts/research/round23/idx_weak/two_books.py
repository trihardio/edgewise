"""The two IDX books of the portfolio (Vote Book one session sooner, 1% band; Neural Three on five weekdays) with the earnings-yield flag, from round 22's reviewer's simulator (as in round22/portfolio/pairs_idx.py). Flagged = target zero, the money goes to the book's
other targets (at most 1.25x). Twins: flags dealt to other liquid filers of the same week. -> data/two.parquet"""
import runpy, sys, pathlib; sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent; RR = HERE.parents[1]; V = RR / "round22/review_idx_books_2"; sys.path[:0] = [str(V)]
from vb import *
HERE = pathlib.Path(__file__).resolve().parent; RR = HERE.parents[1]
sys.argv = ["r2.py", "new", "new_refit", "none"]; G = runpy.run_path(str(V / "r2.py")); t = G["t"]
import pandas as pd; sys.path.insert(0, str(HERE)); import eyflag as E
src = np.asarray(t.src); bad = np.isin(src, (1, 3, 4)) & (t.yr >= 2013)[:, None] & (t.a["tr"] > 0) & np.isfinite(t.vw); t.a["O"][:] = np.where(bad, t.vw, t.a["O"])
days = pd.DatetimeIndex(t.days); names = [str(x)[:4] for x in np.load(RR / "round22/idx_books_2/data/new/names.npy")]; L = pd.read_parquet(HERE / "data/ey.parquet"); i0 = days.searchsorted(pd.Timestamp("2019-07-01")); out = {}; assert len(names) == t.N
def refill(W, m): X = np.where(m, 0, W); a, b = W.sum(1), X.sum(1); return X * np.minimum(np.where(b > 0, a / np.maximum(b, 1e-9), 1), 1.25)[:, None]
Ws = {}
for cx in (1., 2.):
    P = np.zeros((t.T, t.N)); on = np.ones(t.T, "uint8"); Wn = np.asarray(Book(t, cx=cx).target(True), float)
    for k in range(5): t.voter(1, (1, 3, 4, 0), off=k, W=P, on=on, w=.2, sized=0, cx=cx)
    Ws[cx] = (Wn, P)
def run(m, cx=1.):
    Wn, P = Ws[cx]; f = (lambda W: W) if m is None else (lambda W: refill(W, m)); return np.asarray(t.account(np.ascontiguousarray(f(Wn)), .01, cx=cx)["ret"])[i0:], np.asarray(t.account(np.ascontiguousarray(f(P)), .02, rate=0 * t.rate, cmax=1 / 3 + 1e-9, cx=cx)["ret"])[i0:]
VS = {"vote": E.vote(L, days, names)} | {f"{q}|{n}": E.mask(L, days, names, q, n) for q in (.1, .2, .3, .4, .5) for n in (20, 60, 0)}
for cx, z in ((1., ""), (2., "_x2")):
    for k, m in ({"base": None} | VS | {"late": E.vote(L, days, names, 3)}).items():
        if cx == 2. and k not in ("base", "vote", "0.3|0", "0.5|0"): continue
        a, b = run(m, cx); out[f"v|{k}{z}"], out[f"n|{k}{z}"] = a, b
rng = np.random.default_rng(7)
for k in range(40):
    T = E.twins(L, rng)
    for n, m in (("vote", E.vote(T, days, names)), ("0.3|0", E.mask(T, days, names, .3, 0))): a, b = run(m); out[f"v|{n}~{k}"], out[f"n|{n}~{k}"] = a, b
x = pd.DataFrame(out, days[i0:]).astype("float32"); x.to_parquet(HERE / "data/two.parquet"); Y0 = "2020"
def st(r): e = (1 + r).cumprod(); return 100 * (e.iloc[-1] ** (243 / len(r)) - 1), r.mean() / r.std() * 243 ** .5, -100 * (e / e.cummax() - 1).min()
for b, nm in (("v", "Vote Book sooner"), ("n", "Neural Three, five days")):
    B = x[f"{b}|base"][Y0:]; y = st(B); print(f"== {nm} since {Y0}: {y[0]:.1f}% Sh {y[1]:.2f} fall {y[2]:.1f}")
    for k in list(VS) + ["late"]: r = x[f"{b}|{k}"][Y0:]; z = st(r); d = r - B; print(f"  {k:7s} {z[0] - y[0]:+5.1f} dSh {z[1] - y[1]:+.2f} fall {z[2]:.1f} t {d.mean() / d.std() * len(d) ** .5:+.1f} |", " ".join(f"{100 * v:+.1f}" for v in d.groupby(d.index.year).sum()))
    B2 = st(x[f"{b}|base_x2"][Y0:]); print("  2x costs:", {k: f"{st(x[f'{b}|{k}_x2'][Y0:])[0] - B2[0]:+.1f}, {st(x[f'{b}|{k}_x2'][Y0:])[1] - B2[1]:+.2f}" for k in ("vote", "0.3|0", "0.5|0")})
    for n in ("vote", "0.3|0"): a = np.array([st(x[f"{b}|{n}~{k}"][Y0:]) for k in range(40)]); z = st(x[f"{b}|{n}"][Y0:]); print(f"  twins of {n}: mean {a[:, 0].mean() - y[0]:+.1f} best {a[:, 0].max() - y[0]:+.1f}, Sharpe {a[:, 1].mean() - y[1]:+.2f} best {a[:, 1].max() - y[1]:+.2f}; real beats {100 * (a[:, 0] < z[0]).mean():.0f}% / {100 * (a[:, 1] < z[1]).mean():.0f}%")
