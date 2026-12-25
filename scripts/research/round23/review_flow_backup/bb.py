"""Claim 2, the Backup Book, combined by my own code on a panel with all coins the parts hold. Rows are fill days (04:00 UTC)."""
import sys
from base import *
import lib
w0 = np.load(D / "data/wide.npz"); lib.C = CW = [str(x) for x in w0["coins"]]; lib.k = KW = len(CW); k0 = k; M0 = M; CAN0 = CAN
lib.Z = {"O": w0["O"], "last": w0["last"], "last_t": w0["last_t"]}; lib.F = w0["F"].astype(float); lib.COST = np.array([5e-4 + (1e-2 if meme(c) else 2e-4 if c in ("BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT") else 1e-3) for c in CW])
lib.R1, lib.CAN = lib.prices(); assert np.allclose(lib.R1[:, :k0], R1) and lib.CAN[:, :k0].shape == CAN0.shape
wide = lambda W: np.hstack([W, np.zeros((n, KW - W.shape[1]))])
def place(W, dd, cc, lag=0):
    """rows of W by date (moved `lag` days later) and coin into the wide panel; tells what found no place"""
    dd = pd.DatetimeIndex(np.asarray(dd).astype("datetime64[D]").astype("datetime64[s]")) + pd.Timedelta(days=lag); J = {c: j for j, c in enumerate(CW)}; W = np.nan_to_num(np.asarray(W, float)); i = days.get_indexer(dd); j = np.array([J.get(str(c).split(":")[-1], -1) for c in cc])
    out = np.zeros((n, KW)); out[np.ix_(i[i >= 0], j[j >= 0])] = W[np.ix_(i >= 0, j >= 0)]; return out
RC = RS / "round22/coin_books_2/data"
def parts(lab=True):
    """target weights of the nine parts; lab=True: Bybit's table and Picker as the lab had them"""
    c = np.load(D / 'data/crowds.npz'); q = 'lab' if lab else 'rep'; P = {'lean': np.load(D / f'data/w_both_{q}.npy'), 'leanB': c['leanB'], 'fade': c[f'fade_{q}'], 'fadeB': c['fadeB']}; P = {a: wide(v.astype(float)) for a, v in P.items()}
    z = np.load(D.parent / "flow_backup/data/gate.npz"); P["gate"] = place(z["W_J_100"], z["idx"], z["cols"]); P["gate101"] = place(z["W_J_101"], z["idx"], z["cols"])
    z = np.load(RC / "miner.npz", allow_pickle=True); P["miner"] = place(pd.DataFrame(z["P"].astype(float)).ewm(span=5, adjust=False).mean().to_numpy(), z["days"], z["cols"], 1)
    q = np.load(RC / "panel.npz", allow_pickle=True); v = np.load(RS / "round19/review_ml_crypto/data/P_AVERAGE.npy"); P["picker"] = place(v, pd.date_range("2020-01-01", periods=len(v)), q["cols"])
    if lab: P["picker"][days > "2026-12-01"] = 0
    z = np.load(D.parent / "flow_backup/data/nonflow.npz"); P["facts"] = place(z["raw"], z["days"], z["cols"], 1); return P
FAMS = {"crowds": ["lean", "leanB", "fade", "fadeB"], "gate": ["gate", "gate101"], "miner": ["miner"], "picker": ["picker"], "facts": ["facts"]}
SR = lambda x: float(x.mean() / x.std() * 365 ** .5) if len(x) and x.std() > 0 else np.nan
def on_ret(W): x = lib.account(W, .0005); return x.where(pd.Series(np.abs(W).sum(1) > 0, days).reindex(x.index))
inv = lambda R: 1 / R.rolling(120, min_periods=60).std().shift(2)
norm = lambda w: w.div(w.sum(axis=1).replace(0, np.nan), axis=0).fillna(0)
def target(W, tv=.15, cap=1.5): x = lib.account(W, .0005); s = (tv / 365 ** .5 / x.rolling(60, min_periods=40).std().shift(2)).ewm(span=5).mean().reindex(days).fillna(0).to_numpy(); return W * np.minimum(s, cap / np.maximum(np.abs(W).sum(1), .05))[:, None]
def combine(P, R, fams=FAMS, choose=True, months=(1, 7)):
    """P banned part weights, R their own daily returns. A part is in for half a year when its past Sharpe is above 0 with 120 days or more."""
    on = pd.DataFrame(1. if not choose else 0., days, list(P))
    if choose:
        cut = [t for t in pd.date_range("2022-01-01", days[-1], freq="MS") if t.month in months]
        for a, z in zip(cut, cut[1:] + [days[-1] + pd.Timedelta(days=1)]):
            for q in P: h = R[q][R.index <= a - pd.Timedelta(days=2)].dropna(); on.loc[(days >= a) & (days < z), q] = float(len(h) >= 120 and SR(h) > 0)
    iv = inv(R).where(R.notna()).reindex(days).fillna(0); FW, FR = {}, {}
    for f, ks in fams.items(): w = norm(iv[ks] * on[ks]); FW[f] = sum(w[q].to_numpy()[:, None] * P[q] for q in ks); FR[f] = on_ret(FW[f])
    FR = pd.DataFrame(FR); w = norm(inv(FR).where(FR.notna()).reindex(days).fillna(0)); return sum(w[f].to_numpy()[:, None] * FW[f] for f in fams), on
S0, E0 = "2022-06-01", "2026-11-30"
def tell(nm, W, two=True, a=S0, z=E0):
    x = lib.account(W, .0005)[a:z]; s = stat(x); t = f" 2x {(q := stat(lib.account(W, .0005, 2.)[a:z]))['cagr']}/{q['sharpe']}" if two else ""; print(f"{nm:52s} {s['cagr']} {s['sharpe']} fall {s['dd']}{t} {s['yr']}", flush=True); return x
