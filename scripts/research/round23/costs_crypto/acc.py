"""One account for old and new ways of trading. Row t of W is traded at t's fill, ret/net run to the next fill, every trade pays `side` (fee 0.05% + 2 bps majors, 10 alts, 100 memecoins).
gap: how far (share of the account) a coin may sit from its target before it trades, a number, a row of coins or a matrix; part: which share of the way a coin outside goes (1 = to the target, 'edge' = to the edge of the gap)."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np, pandas as pd
ME = Path(__file__).resolve().parent
LIVE = dict(flow=.002, flow_list=.002, machine=.0, miner=.002)          # bands that already run (flat, to the target)
ALL = ("flow", "flow_list", "machine", "ml", "picker", "miner", "lean", "lean_list", "lean_okx", "lean_two", "lean_all", "gate")

def load(b):
    Z = np.load(ME / f"data/bk_{b}.npz", allow_pickle=True); B = {k: Z[k] for k in Z.files}
    for k in ("W", "ret", "net"): B[k] = B[k].astype(float)
    B["d"] = pd.DatetimeIndex(B["d"]); B["start"] = str(B["start"]); B["W"] = np.where(B["al"], B["W"], 0); B["cols"] = [str(c) for c in B["cols"]]; return B

def acct(B, gap=0., part=1., k=1., W=None, speed=1., close=True, detail=False, side=None, always=None):
    """close: a coin without a target is closed at once. speed: share of the distance traded each day. always: matrix of coins that must go to target."""
    W = B["W"] if W is None else W; ret, net, al = B["ret"], B["net"], B["al"]; sd = (B["side"] if side is None else side) * k; T, N = W.shape; h = np.zeros(N); out, tn, co = np.zeros(T), np.zeros(T), np.zeros(T); H = np.zeros((T, N), np.float32) if detail else None
    G = np.asarray(gap, float); two = G.ndim == 2; edge = part == "edge"
    for t in range(T):
        w = W[t]; e = w - h; a = np.abs(e); g = G[t] if two else G; go = a > g; e2 = e - np.sign(e) * g if edge else e * part
        n = np.where(go, h + e2 * speed, h); z = (w == 0) & (h != 0)
        if close: n = np.where(z, 0, n)
        n = np.where(al[t], n, 0)
        d = np.abs(n - h); c = (d * sd).sum(); p = (n * net[t]).sum(); out[t] = p - c; tn[t] = d.sum(); co[t] = c; h = n * (1 + ret[t]) / (1 + p - c)
        if detail: H[t] = n
    s = B["d"] >= B["start"]; f = lambda x: pd.Series(x[s], B["d"][s]); r = (f(out), f(tn), f(co)); return (*r, H) if detail else r

def st(x):
    x = x.dropna(); e = (1 + x).cumprod(); return dict(y=100 * (e.iloc[-1] ** (365 / len(x)) - 1), sr=x.mean() / x.std() * 365 ** .5, dd=100 * (1 - e / np.maximum(e.cummax(), 1)).max(), vol=100 * x.std() * 365 ** .5)

def gain(x, b):
    """points a year at the old form's swings, and t of the daily difference"""
    i = x.index.intersection(b.index); x, b = x[i], b[i]; q = x * b.std() / x.std(); d = q - b; return 36500 * d.mean(), d.mean() / d.std() * len(d) ** .5 if d.std() > 0 else 0.

if __name__ == "__main__":
    # self-check by hand: one coin doubles, target stays 50%; band to the edge
    B = dict(W=np.array([[.5], [.5]]), ret=np.array([[1.], [0.]]), net=np.array([[1.], [0.]]), al=np.ones((2, 1), bool), side=np.array([.01]), d=pd.DatetimeIndex(["2024-01-01", "2024-01-02"]), start="2024")
    r, t, c = acct(B); assert abs(r.iloc[0] - .495) < 1e-12 and abs(t.iloc[1] - (1 / 1.495 - .5)) < 1e-12
    r, t, c = acct(B, .1, "edge"); assert abs(t.iloc[0] - .4) < 1e-12 and abs(t.iloc[1] - (.8 / 1.396 - .6 if .8 / 1.396 > .6 else 0)) < 1e-12; print("acct ok")
