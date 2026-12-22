"""IDX panel (round 14's, today's listing, 2000 to 2026-12-11) as float arrays + rule signals; per-event trades with exit variants."""
import os, sys, warnings; warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "round17/idx"))
BUY, SELL = .0015, .0025; OFF = os.environ.get("IDX_SRC", "")
def official(lib):
    p = pd.read_parquet(HERE / "data/panel_off.parquet"); m = {k: p.pivot(index="day", columns="sym", values=c).astype("float32") for k, c in dict(O="open", H="high", L="low", C="close", V="volume", R="raw").items()}; m["D"] = m["C"] * 0
    m["X"] = IHSG().reindex(m["C"].index, method="ffill"); return m
def IHSG():
    x = pd.read_csv(HERE.parents[1] / "round14/regimes_idx.csv", usecols=["time", "close"]); return pd.Series(x.close.to_numpy(), pd.to_datetime(x.time).dt.tz_convert(None).dt.normalize())
def load():
    f = HERE / f"data/idx{OFF}.npz"
    if not f.exists():
        import lib, book
        m = official(lib) if OFF else lib.load(sealed=True); P = book.prep(m); ft = lib.feats(m)
        sig = pd.read_parquet(HERE / f"data/idx_sig{OFF}.parquet"); C = m["C"]; rules = sorted(sig.rule.unique()); d = C.index.get_indexer(sig.day); j = C.columns.get_indexer(sig.sym)
        ok = (d >= 0) & (j >= 0); S = np.zeros((len(rules), *C.shape), bool); S[pd.Categorical(sig.rule, rules).codes[ok], d[ok], j[ok]] = True
        np.savez(f, day=C.index.values, sym=np.array(C.columns, dtype=str), rules=np.array(rules), S=S, X=m["X"].to_numpy(float), val20=ft["val20"].to_numpy("float32"), base=(m["liq"] | m["mid"]).to_numpy(),
                 **{k: P[k].astype("float32") if P[k].dtype != bool else P[k] for k in ("O", "H", "L", "C", "Cf", "R", "tick", "ara", "nosell")}, V=m["V"].to_numpy("float32"))
    z = np.load(f); return {k: z[k] for k in z.files}
def roll(x, n, f, mp=None): return getattr(pd.DataFrame(x).rolling(n, min_periods=mp or int(.9 * n)), f)().to_numpy()
def ind(Z):
    Cf, H, L = Z["Cf"], Z["H"], Z["L"]; pc = np.vstack([Cf[:1], Cf[:-1]]); tr = np.fmax(H - L, np.fmax(abs(H - pc), abs(L - pc)))
    e = lambda n: pd.DataFrame(tr).ewm(alpha=1 / n, min_periods=n, ignore_na=True).mean().to_numpy()
    return dict(a14=e(14), a22=e(22), h22=roll(Cf, 22, "max"), m50=roll(Cf, 50, "mean"), m100=roll(Cf, 100, "mean"), m200=roll(Cf, 200, "mean"))
def trade(Z, I, t0, j, T=60, trail=3., ma=None, stop=3., k=1.0, delay=0):
    """Signal at close t0; buy next open (skip upper-limit opens); intraday stop; close-based exits sold next open. -> (e, x, net return, R)"""
    O, H, L, Cf, tk, ns = Z["O"], Z["H"], Z["L"], Z["Cf"], Z["tick"], Z["nosell"]; n = len(O); e = t0 + 1 + delay
    if e >= n or not np.isfinite(O[e, j]) or Z["ara"][e, j] or not np.isfinite(I["a14"][t0, j]): return None
    raw = O[e, j]; cost = raw * (1 + k * tk[e, j]) * (1 + k * BUY); at = I["a14"][t0, j]; st = raw - stop * at; q = False; x = None
    for t in range(e, min(n, e + T + 30)):
        ok = np.isfinite(O[t, j]) and not ns[t, j]
        if q and ok: x = O[t, j]; break
        if not q and ok and L[t, j] <= st: x = min(st, O[t, j]) if t > e else st; break
        if t - e >= T - 1 or (trail and Cf[t, j] < I["h22"][t, j] - trail * I["a22"][t, j]) or (ma and Cf[t, j] < I[ma][t, j]): q = True
    if x is None: x = Cf[t, j]
    net = x * (1 - k * tk[t, j]) * (1 - k * SELL) / cost - 1
    return e, t, net, net / (stop * at / raw)
