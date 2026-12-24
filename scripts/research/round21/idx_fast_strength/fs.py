"""Shared pieces: round 20's account engine and arrays, plus this lab's own arrays in data/."""
import sys, pathlib; sys.dont_write_bytecode = True
ME = pathlib.Path(__file__).resolve().parent; D = ME / "data"; I20 = ME.parents[1] / "round20/idx_improve"; sys.path.append(str(I20))
from lib import *; import lib as _l
ME = pathlib.Path(__file__).resolve().parent; D = ME / "data"
def d_(n): return np.load(D / f"{n}.npy", mmap_mode="r")
def log(tag, n, note):
    f = ME / "trials.csv"; new = not f.exists()
    with open(f, "a", encoding="utf-8") as h: h.write(("when,script,versions,what\n" if new else "") + f'{pd.Timestamp.now():%Y-%m-%d %H:%M},{tag},{n},"{note}"\n')
if not (D / "quoted.npy").exists():                 # round 20's R.npy was overwritten by r.npy (the disk ignores capitals), so its lots were not real lots: take the quoted price from round 19's file
    z = np.load(ME.parents[1] / "round19/ml_idx/data/px.npz"); i = pd.DatetimeIndex(z["idx"]); np.save(D / "quoted.npy", np.ascontiguousarray(z["R"][i.searchsorted(IDX[0]):][:, np.searchsorted(z["cols"], COLS)]))
_l._m["R"] = np.load(D / "quoted.npy", mmap_mode="r")
BR = m("br"); OK = lambda a, b: slice(at(a), at(b))
def lagk(n): C = m("C"); return np.vstack([np.full((n, N), np.nan, "float32"), C[n:] / C[:-n] - 1])
def fwd(n, h=0):                                      # return from the close of t+h to the close of t+h+n
    C = m("C"); o = np.full((T, N), np.nan, "float32"); o[:T - n - h] = C[h + n:] / C[h:T - n] - 1; return o
def prank(x, U=None): U = m("U") if U is None else U; return pd.DataFrame(np.where(U, x, np.nan)).rank(axis=1, pct=True).to_numpy("float32")
def roll_rank(s, n=729): return pd.Series(s).rolling(n, min_periods=243).rank(pct=True).to_numpy()
BL20 = np.zeros(T)                                    # idle rupiah: 80% of the interbank rate, round 20's series
def bills():
    global BL20
    f = D / "bills.npy"
    if not f.exists():
        import os; cwd = os.getcwd(); sys.path.append(str(I20)); import chain2; np.save(f, np.asarray(chain2.RP, float))
    BL20 = np.load(f); return BL20
KW = dict(rate=bills(), minw=.004, smax=.1); W0 = np.load(ME.parents[1] / "round20/review_idx_improve/labfix/data/W_1gfix.npy", mmap_mode="r")
def Q(W, start="2010-01-01", **k): return run([], W=W, start=start, **{**KW, **k})
bl = pd.Series(BL20, IDX)
def eqr(r, r0):                                       # r scaled to the volatility of r0, the rest in (or borrowed at) bills
    b = bl.reindex(r.index); a = r0.std() / r.std(); return a * r + (1 - a) * b
def line(n, r, r0=None, y=False):
    s = st(r); e = r - bl.reindex(r.index); t = f"{n:44s} {s['cagr']:5.1f}% Sh {s['sh']:.2f} xSh {e.mean() / e.std() * 243 ** .5:.2f} DD {s['dd']:4.1f}"
    if r0 is not None: q = eqr(r, r0); t += f" | same risk {cagr(q):5.1f}% DD {dd(q):4.1f} | halves xSh " + " ".join(f"{(e[a:b].mean() / e[a:b].std() - (r0 - bl.reindex(r0.index))[a:b].mean() / r0[a:b].std()) * 243 ** .5:+.2f}" for a, b in (("2011", "2015"), ("2016", "2019"), ("2020", "2022"), ("2023", "2026")))
    print(t + (" | " + " ".join(f"{v:+d}" for v in years(r).values()) if y else ""), flush=True)
