"""One coin book with and without loser flags on its long side. coin_books.py <flow|picker|ml|rotation|lean> [random draws]. refill = the money of a banned long goes to the book's other longs; cash = it stays idle."""
import os, sys, pathlib, time, warnings
warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True; os.environ["DEC"] = os.environ["EXT"] = "1"
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; RR = ME.parents[1]; R19, R20 = RR / "round19", RR / "round20"
from coin_flags import bare


def flow():
    sys.path.insert(0, str(R19 / "review_flowbook")); import rv
    W = pd.read_parquet(ME / "data/flow_w.parquet").reindex(columns=rv.cols).to_numpy(float); return rv.idx.tz_localize(None), rv.cols, W, 0, lambda w, c=1.: rv.simulate(w, cmult=c).ret.tz_localize(None)["2022":]


def picker(f="P_AVERAGE"):
    os.chdir(R19 / "review_ml_crypto"); sys.path.insert(0, "."); import sim as s
    W = np.load(f"data/{f}.npy").astype(float); d = s.days.tz_localize(None)[:len(W)]; pad = len(s.days) - len(W); full = lambda w: np.vstack([w, np.zeros((pad, w.shape[1]))]) if pad else w
    return d, list(s.coins), W, 1, lambda w, c=1.: pd.Series(s.run(full(w), k=c), s.days.tz_localize(None)).iloc[:len(W)]["2022":]


def rotation():
    sys.path.insert(0, str(R19 / "review_trend")); import rot
    W = np.load(R19 / "review_trend/data/chain.npz")["WW"].astype(np.float64); return pd.DatetimeIndex(rot.dates).tz_localize(None), [str(n) for n in rot.names], W, 0, lambda w, c=1.: pd.Series(rot.sim(np.ascontiguousarray(w), rot.COST * c)[0], pd.DatetimeIndex(rot.dates).tz_localize(None))["2022":]


def lean():
    sys.path.insert(0, str(R20 / "review_insider_crypto")); import r2_lean as r2
    W = np.load(R20 / "review_insider_crypto/data/my_weights.npz")["W"].astype(float); r, f, can = r2.returns(); return r2.days, r2.C, W, 0, lambda w, c=1.: pd.Series(r2.pnl(w, r, f, .0015 * c)[0], r2.days)["2023-11":"2026-12-21"]


BOOKS = dict(flow=flow, picker=picker, ml=lambda: picker("F_average"), rotation=rotation, lean=lean)


def ban(W, M, refill=True):
    L = np.maximum(W, 0); K = np.where(M, 0, L); out = np.where(W > 0, K, W)
    if refill:
        a, b = L.sum(1), K.sum(1); m = np.where(b > .1 * a, a / np.maximum(b, 1e-12), 1); out = np.where(out > 0, out * np.minimum(m, 2)[:, None], out)
    return out


def st(r): e = (1 + r).cumprod(); return 100 * (e.iloc[-1] ** (365 / len(r)) - 1), r.mean() / r.std() * 365 ** .5, 100 * (1 - e / np.maximum(e.cummax(), 1)).max()


if __name__ == "__main__":
    b, K = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0; D, names, W, lag, f = BOOKS[b](); pos = {}; [pos.setdefault(bare(n), []).append(i) for i, n in enumerate(names)]; T = len(D); rng = np.random.default_rng(3)
    F = pd.read_parquet(ME / "data/coin_flags.parquet"); base = f(W); z0 = st(base); R = {"base": base}; print(b, "base cagr %.1f sharpe %.2f dd %.1f" % z0, ((1 + base).groupby(base.index.year).prod().sub(1) * 100).round(1).to_dict(), flush=True)
    KS = {k: [k] for k in F.kind.unique()} | {"mission": ["team", "borrow", "unlock14d3"], "team30+borrow+unl30": ["team30", "borrow", "unlock30d5"]} | {"borrow+unlock": ["borrow", "unlock30d5"], "borrow50+unlock3": ["borrow50", "unlock30d3"], "borrow200+unlock10": ["borrow200", "unlock30d10"], "borrow+unlock60": ["borrow", "unlock60d10"], "b+u+watch": ["borrow", "unlock30d5", "binance watch list", "delist notice"]}
    if len(sys.argv) > 3: KS = {k: v for k, v in KS.items() if k not in ("team", "whale", "mission", "team30", "team30+borrow+unl30", "unlock7d2", "unlock30d20", "unlock14d3")}; RD = {}
    for k, ks in KS.items():
        E = [(a, j, q.n) for q in F[F.kind.isin(ks)].itertuples() for j in pos.get(q.coin, ()) for a in [D.searchsorted(q.d0) + lag] if q.d0 >= D[0]]
        def mk(E):
            M = np.zeros(W.shape, bool)
            for a, j, n in E: M[a:a + int(n), j] = True
            return M
        M = mk(E); hit = (M & (W > 1e-6)); s = pd.Series((np.where(hit, W, 0)).sum(1) / np.maximum(np.maximum(W, 0).sum(1), 1e-9), D)["2022":]
        for m in ("refill", "cash"):
            r = f(ban(W, M, m == "refill")); R[f"{k}|{m}"] = r; z = st(r); d = r - base
            ln = f"{k:20s} {m:6s} long money banned {100 * s.mean():4.1f}% | d_cagr {z[0] - z0[0]:+5.1f} d_sh {z[1] - z0[1]:+.2f} dd {z[2]:.0f} t {d.mean() / d.std() * len(d) ** .5 if d.std() > 0 else 0:+.1f} | " + " ".join(f"{100 * v:+.1f}" for v in d.groupby(d.index.year).sum())
            if K and m == "refill" and s.mean() > .002:
                # same spells, another coin the book is long on the first day the spell meets it
                H = []
                for a, j, n in E:
                    w = np.flatnonzero(W[a:a + int(n), j] > 1e-6)
                    if len(w): H.append((a + w[0], a, j, n))
                q = []
                for _ in range(K):
                    G = []
                    for t, a, j, n in H:
                        c = np.flatnonzero((W[t] > 1e-6) & ~M[t]); 
                        if len(c): G.append((a, rng.choice(c, p=None), n))
                    q.append([x - y for x, y in zip(st(f(ban(W, mk(G)))), z0)])
                if len(sys.argv) > 3: RD[k] = q
                q = np.array(q); ln += f" || random: d_cagr {np.median(q[:, 0]):+.1f} (95% {np.percentile(q[:, 0], 95):+.1f}), real beats {100 * (q[:, 0] < z[0] - z0[0]).mean():.0f}% / Sharpe {100 * (q[:, 1] < z[1] - z0[1]).mean():.0f}%"
            print(ln, flush=True)
        if k == "borrow+unlock": x, y = f(ban(W, M), 2.), f(W, 2.); print("   2x costs: base cagr %.1f sharpe %.2f" % st(y)[:2], "vetoed %.1f %.2f" % st(x)[:2]); R["base2"], R["bu2"] = y, x
    if len(sys.argv) > 3: import pickle; pickle.dump(RD, open(ME / f"data/coinr_{b}.pkl", "wb")); b += "_2"
    pd.DataFrame(R).to_parquet(ME / f"data/coin_{b}.parquet")
