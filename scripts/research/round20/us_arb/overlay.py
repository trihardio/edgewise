"""Make Discount Snapback's fall smaller: hedges, gates, volatility control on the funds really held. All decisions for the day
close t to t+1 use prices up to close t-1 (weights are the book's own at close t). -> data/overlay.pkl"""
from cef import *
b = np.load(D / "cef_books.npz"); p = np.load(D / "cef_panel.npz"); ix = pd.DatetimeIndex(b["days"]); T = len(ix); R = p["R"]; R20 = H.parent
def etf(s):
    f = D / "yh" / f"{s}.parquet"; f = f if f.exists() else R19 / f"wildcard/data/us/{s}.parquet"
    return pd.read_parquet(f).adj.reindex(ix).ffill(limit=3).pct_change(fill_method=None)
E = pd.DataFrame({s: etf(s) for s in ("SPY", "TLT", "HYG", "LQD", "IWM", "MUB")}); E["CR"] = E.HYG.where(ix >= "2008-01-01", E.LQD)
BOR = {"SPY": .005, "TLT": .005, "CR": .02, "IWM": .005, "MUB": .01}
elig = p["elig"]; avg = pd.Series(np.nanmean(np.where(np.roll(elig, 2, 0), R, np.nan), 1), ix).fillna(0)
def betas(W, hs, n=250, half=None):
    """betas of today's holdings from 3-day returns of the past n days ending yesterday"""
    X = E[hs].fillna(0).rolling(3).sum().to_numpy(); B = np.zeros((T, len(hs))); w = np.ones(n) if half is None else .5 ** (np.arange(n)[::-1] / half); s0 = max(n + 5, int(np.argmax(W.sum(1) > 0)))
    C = np.vstack([np.zeros((1, R.shape[1])), np.cumsum(R, 0, dtype="f8")])
    for t in range(s0, T):
        j = np.flatnonzero(W[t]); a = t - n; y3 = (C[a:t, j] - C[a - 3:t - 3, j]) @ W[t, j]      # 3-day sums ending a-1..t-1
        x = X[a - 1:t - 1]; xw = x * w[:, None]; B[t] = np.linalg.solve(xw.T @ x + 1e-5 * n * np.eye(len(hs)), xw.T @ y3)
    return B.clip(-2, 2)
def hedge(x, B, hs, g=1.0, cost=.0005):
    """x: long book return; short g*B of each ETF from close t. g: number or series known at t-1."""
    g = pd.Series(g, ix) if np.isscalar(g) else g; e = B * g.to_numpy()[:, None]; r = E[hs].fillna(0).to_numpy()
    pnl = np.r_[0, (e[:-1] * r[1:]).sum(1)]; tc = np.abs(np.diff(e, axis=0, prepend=0)).sum(1) * cost; bor = np.r_[0, (np.abs(e[:-1]) * np.array([BOR[h] for h in hs])).sum(1)] / 252
    return x - pnl - tc - bor
def lag(s): return s.shift(1).fillna(False).astype(float)
lvl = lambda r: (1 + r.fillna(0)).cumprod()
SP, AV, CRl = lvl(E.SPY), lvl(avg), lvl(E.CR)
G = {"spy200": lag(SP < SP.rolling(200).mean()), "avg100": lag(AV < AV.rolling(100).mean()), "avg50": lag(AV < AV.rolling(50).mean()), "cr50": lag(CRl < CRl.rolling(50).mean()), "avg20": lag(AV < AV.rolling(20).mean())}
md = pd.Series(np.nanmedian(np.where(elig, p["disc"], np.nan), 1), ix); G["wid10"] = lag(md.diff(10) < -.01); v20 = avg.rolling(20).std() * 252 ** .5; G["vol20"] = lag(v20 > v20.rolling(500, min_periods=250).quantile(.8))
def voltgt(x, tgt, n=40, cap=1.0, cost=.003):
    """scale the whole book; a change of size pays the fund spread"""
    v = x.rolling(n).std().shift(1) * 252 ** .5; s = (tgt / v).clip(upper=cap).fillna(cap); s = (s * 10).round() / 10
    return x * s.shift(1).fillna(cap) - s.diff().abs().fillna(0) * cost, s
if __name__ == "__main__":
    BK = {k[:-2]: (pd.Series(b[k], ix), b[k[:-2] + "_W"]) for k in b.files if k.endswith("_x")}; res = {}
    show("average fund", avg); show("SPY", E.SPY)
    x = sum(v[0] for v in BK.values()) / len(BK); W = sum(v[1] for v in BK.values()) / len(BK); show("six books averaged", x); res["base"] = x
    for hs in (["SPY"], ["SPY", "TLT"], ["SPY", "TLT", "CR"]):
        for n, hf in ((250, None), (250, 60)):
            B = betas(W, hs, n, hf); nm = "+".join(hs) + ("" if hf is None else " hl60"); y = hedge(x, B, hs); show("hedged " + nm, y); res[nm] = y
            if hs == ["SPY", "TLT", "CR"] or hs == ["SPY"]:
                for g in ("spy200", "avg100", "avg50", "avg20", "cr50", "wid10", "vol20"): y = hedge(x, B, hs, G[g]); show(f"  only when {g}", y); res[nm + "|" + g] = y
    for g in ("spy200", "avg100", "avg50", "avg20", "cr50", "wid10", "vol20"): y = x * (1 - G[g].shift(1).fillna(0)) - G[g].diff().abs().fillna(0) * .003; show(f"cash when {g}", y); res["cash|" + g] = y
    for t in (.10, .15): y, s = voltgt(x, t); show(f"vol target {t}", y); res[f"vt{t}"] = y
    pd.to_pickle(dict(res=pd.DataFrame(res), W=W, x=x), D / "overlay.pkl"); r = pd.DataFrame(res)["2006":]
    print("base", yrs(r["base"])); print("SPY+TLT+CR", yrs(r["SPY+TLT+CR"]))
