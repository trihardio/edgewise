"""Reports -> cash account, on round 20's checked IDX simulator (next open, 0.15% / 0.25% fees, one tick a side, whole lots, 5% of a day's value, no buying at
the upper limit or selling at the lower). A report is decided on at the close of its own session `t` and bought at t+1's open."""
import pathlib, sys, warnings
sys.dont_write_bytecode = True; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; D = ME / "data"; sys.path.insert(0, str(ME.parents[1] / "round20/idx_improve"))
import lib as L
L._m["R"] = np.load(D / "quoted.npy", mmap_mode="r")          # the simulator's lots need the real price; the file of that name holds returns
sys.path.insert(0, str(ME))          # round 20 has a chain.py too
T, N, IDX = L.T, L.N, L.IDX
EV = None


def events():
    global EV
    if EV is None: EV = pd.read_parquet(D / "ranked.parquet")
    return EV


def grid(e, val, fresh=1):
    """T x N matrix: the value of a report on the session it is decided on (and `fresh`-1 more)."""
    a = np.full((T, N), np.nan, "float32"); t, j, v = e.t.to_numpy(), e.j.to_numpy(), np.asarray(val, "float32")
    for k in range(fresh): i = np.minimum(t + k, T - 1); a[i, j] = v
    return a


def state(e, val, life=110):
    """T x N matrix: value of the latest report known at each close, for `life` sessions."""
    return pd.DataFrame(grid(e, np.where(np.isfinite(val), val, -9e9))).ffill(limit=life).replace(-9e9, np.nan).to_numpy("float32")


def gate(kind):
    br, C = L.m("br"), None
    g = np.ones(T, bool)
    if kind == "br4": g = np.asarray(br) > .4
    if kind == "br3": g = np.asarray(br) > .3
    return g


def book(e, val, ok, K=10, hold=60, trail=0., stop=0., mg="none", trend=None, fresh=1, nextrep=False, maonly=None, seed=0, full=False, k=1., cap=1e8, lag=0, start="2019-07-01", maxnew=0):
    """val: rank value, higher is better; ok: which reports may be bought. nextrep: sell when the company's next report is not ok."""
    s = grid(e, np.where(ok & np.isfinite(val), val, np.nan), fresh); g = gate(mg); s[~g] = np.nan; ex = np.zeros((T, N), "uint8")
    if trend == "up": s[~(np.asarray(L.m("C")) > np.asarray(L.m("ma200")))] = np.nan
    if trend == "hi": s[~(np.asarray(L.m("hi")) >= .85)] = np.nan
    if nextrep: b = np.nan_to_num(grid(e, np.where(~(ok & np.isfinite(val)), 1., 0.)), nan=0.); ex |= (b > 0).astype("uint8")
    if maonly: ex |= (np.asarray(L.m("C")) < np.asarray(L.m(maonly))).astype("uint8")
    return L.run([L.sleeve(s, ex, K, trail=trail, stop=stop, tcap=hold)], start=start, k=k, cap=cap, lag=lag, seed=seed, full=full, maxnew=maxnew)


def years(r): return " ".join(f"{int(y)%100}:{v:+d}" for y, v in L.years(r).items())
def line(n, r): s = L.st(r); return f"{n:46s} {s['cagr']:6.1f}% Sh {s['sh']:5.2f} DD {s['dd']:5.1f} | {years(r)}"
