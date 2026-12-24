"""One Jakarta book with and without loser flags. idx_books.py <book> [placebos]. Block = never buy a flagged stock; exit = sell it at the next open too. Daily returns -> data/idxb_<book>.parquet."""
import sys, pathlib, time, warnings
warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; RR = ME.parents[1]; R19, R20 = RR / "round19", RR / "round20"; START = "2020-12-30"
from idx_flags import mask
F = pd.read_parquet(ME / "data/idx_flags.parquet"); PL = np.load(ME / "data/idx_placebo.npz")["codes"]
SETS = {"dirsell": ["dirsell"], "sellers": ["dirsell", "holdsell"], "E new": ["letE"], "has E": ["hasE"], "MSCI out": ["msciout"], "joiners": ["join"], "mission": ["dirsell", "letE", "hasE", "msciout", "join"], "board": ["fca"], "X letter": ["letX"], "L letter": ["letL"], "M letter": ["letM"], "leavers": ["leave"], "MSCI in": ["mscijoin"], "dirbuy (wrong way)": ["dirbuy"]}


def leaders(five=False):
    sys.path.insert(0, str(R19 / "review_idx52w")); import mysim as s
    kw = dict(slots=5, pyr=1) if five else {}
    def f(M=None, ex=False, cost=1.): return s.run(start=START, cost=cost, excl=M, exitma=np.where(M, np.inf, s.s100) if ex else s.s100, **kw)
    return s.days, s.names, f


def neural(three=False):
    sys.path.insert(0, str(R19 / "review_ml_idx")); import sim as s
    L = [s.load(t) for t in "abcde"]; g = L[0][1]; h = np.cumsum(s.trd, 0) >= 253; sc = np.where(h, np.nanmean([x[0] for x in L], 0), np.nan); kw = dict(n=3, keep=12, use_gate=False) if three else dict(n=10, keep=40)
    def f(M=None, ex=False, cost=1.):
        x = sc if M is None else np.where(M, np.nan, sc)
        if M is not None and not ex:                              # keep what is held: a flagged stock stays in the ranking but is never on the buy list
            return s.sim(np.where(M, sc - 1e-9, sc), g, start=START, cost=cost, flag=M, **kw)
        return s.sim(x, g, start=START, cost=cost, **kw)
    src = open(s.__file__).read(); src = src.replace("plan=None):", "plan=None, flag=None):").replace("buyq = [s for s in o if s not in pos][: n + 5]", "buyq = [s for s in o if s not in pos and not (flag is not None and flag[u, s])][: n + 5]"); assert src.count("flag[u, s]") == 1; exec(compile(src, s.__file__, "exec"), s.__dict__)
    return s.days, s.names, f


def vote():
    sys.path.insert(0, str(R20 / "review_idx_improve")); import run2 as r
    D = r.load(); days = D["days"]; W = np.load(R20 / "review_idx_improve/data/final_W.npz")["W"].astype("float64"); S = r.Sim(D); a = days.searchsorted(pd.Timestamp(START)) + 1; rate = r.rates(days); H0 = None
    def f(M=None, ex=False, cost=1.):
        w = W
        if M is not None:
            if ex: w = np.where(M, 0, W)
            else:                                                 # block: weight may not rise while flagged
                w = W.copy(); up = M & (np.vstack([W[:1] * 0, W[:-1]]) < W)
                for t in range(a - 1, len(w)): w[t] = np.where(M[t], np.minimum(w[t], w[t - 1]), w[t])
            s0, s1 = W.sum(1), w.sum(1); w = w * np.minimum(np.where(s1 > 0, s0 / np.maximum(s1, 1e-9), 1), 1.25)[:, None]
        return pd.Series(S.account(a, w, rate, cx=cost)["ret"], days)[START:]
    return days, D["names"], f


def trend(rescue=False):
    sys.path.insert(0, str(R19 / "review_rescue_stocks")); import stress as s
    D = s.load("splice"); Ft = s.features(D, state=False, breadth=0) if rescue else s.features(D); days = pd.DatetimeIndex(D["days"]); pr = lambda v: pd.DataFrame(v).rank(axis=1, pct=True).to_numpy(np.float32)
    if rescue:
        S = np.load(s.ME / "data/sig.npz")["S"].any(0)
        for k in ("mom", "calm"): Ft[k] = np.where(S & Ft["cand"], Ft[k], np.nan).astype(np.float32)
        Ft["sum"] = pr(Ft["mom"]) + pr(Ft["calm"])
    P = s.chain(pd.read_parquet(s.ME / f"data/grid_{'rescue' if rescue else 'splice'}.parquet"))[1]; P = {y: p for y, p in P.items() if y >= 2021}
    def f(M=None, ex=False, cost=1.):
        G = dict(Ft)
        if M is not None:
            for k in ("mom", "calm", "sum"): G[k] = np.where(M, np.nan, Ft[k]).astype(np.float32)
            if ex:
                for k in ("s100", "s200", "hh"): G[k] = np.where(M, 1e12, Ft[k]).astype(np.float32)
        return s.fixed(D, G, P, cm=cost)[START:]
    return days, D["names"], f


def opener():
    sys.path.insert(0, str(R20 / "review_idx_ownership")); import core as s
    I = [q - 1 for q in s.QS if s.DAYS[q] >= pd.Timestamp("2021-01-01")]; S = [(i, list(s.score(i, "val+mom" if s.DAYS[i] < pd.Timestamp("2021-12-01") else "fib+mom").index)) for i in I]; col = {c: k for k, c in enumerate(s.C.columns)}
    def f(M=None, ex=False, cost=1.): return s.run([(i, [c for c in l if M is None or not M[i, col[c]]]) for i, l in S], cost=cost)[0][START:]
    return s.DAYS, s.C.columns, f


def events():
    sys.path.insert(0, str(R19 / "review_events")); import idx as s
    m = s.load(); a = s.feed(); sig = s.sigP(m, a) + s.sigS(m, a) + s.sigH(m); c = list(m["close"].columns); k = {x: i for i, x in enumerate(c)}
    def f(M=None, ex=False, cost=1.): return s.book(m, [q for q in sig if M is None or not M[q[0] - 1, k[q[1]]]], mult=cost)[0][START:]
    return m["close"].index, c, f


BOOKS = dict(leaders10=leaders, leaders5=lambda: leaders(True), neural10=neural, neural3=lambda: neural(True), vote=vote, trend=trend, rescue=lambda: trend(True), opener=opener, events=events)


def st(r):
    r = r["2021":]; e = (1 + r).cumprod(); y = len(r) / 242; return dict(cagr=100 * (e.iloc[-1] ** (1 / y) - 1), sh=r.mean() / r.std() * 242 ** .5, dd=-100 * (e / np.maximum(e.cummax(), 1) - 1).min())


if __name__ == "__main__":
    b, K = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 0; days, names, f = BOOKS[b](); t0 = time.time(); R = {"base": f()}; one = time.time() - t0; z0 = st(R["base"]); print(b, "base", {k: round(v, 2) for k, v in z0.items()}, f"{one:.1f}s a run", ((1 + R["base"]["2021":]).groupby(R["base"]["2021":].index.year).prod().sub(1) * 100).round(1).to_dict(), flush=True)
    for s, ks in SETS.items():
        M = mask(days, names, ks, F)
        for m, ex in (("block", False), ("exit", True)):
            R[f"{s}|{m}"] = r = f(M, ex); z = st(r); d = (r - R["base"])["2021":]; print(f"{s:20s} {m:5s} d_cagr {z['cagr'] - z0['cagr']:+5.1f} d_sh {z['sh'] - z0['sh']:+.2f} dd {z['dd']:.0f} days changed {(d.abs() > 1e-9).sum()} |", " ".join(f"{100 * v:+.1f}" for v in d.groupby(d.index.year).sum()), flush=True)
    pd.DataFrame(R).to_parquet(ME / f"data/idxb_{b}.parquet")
    if K:
        Q = {}
        for s in ("dirsell", "sellers", "mission"):
            sel = F.kind.isin(SETS[s]).values
            for k in range(K):
                G = F[sel].copy(); G["code"] = PL[sel, k]; G = G[G.code != ""]; M = mask(days, names, SETS[s], G)
                for m, ex in (("block", False), ("exit", True)): Q[f"{s}|{m}|{k}"] = f(M, ex)
        Q = pd.DataFrame(Q); Q.astype("float32").to_parquet(ME / f"data/idxp_{b}.parquet"); 
        for s in ("dirsell", "sellers", "mission"):
            for m in ("block", "exit"):
                q = np.array([st(Q[f"{s}|{m}|{k}"])["cagr"] for k in range(K)]) - z0["cagr"]; h = np.array([st(Q[f"{s}|{m}|{k}"])["sh"] for k in range(K)]) - z0["sh"]; r = st(R[f"{s}|{m}"]); print(f"PLACEBO {s} {m}: median d_cagr {np.median(q):+.1f} 95% {np.percentile(q, 95):+.1f}; real beats {100 * (q < r['cagr'] - z0['cagr']).mean():.0f}% on return, {100 * (h < r['sh'] - z0['sh']).mean():.0f}% on Sharpe", flush=True)
