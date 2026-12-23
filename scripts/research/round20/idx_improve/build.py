"""Everything the account simulator needs, as float32 arrays from 2006 on. Prices and facts: round 19's checked panel (ml_idx/data/px.npz: Yahoo
survivors before 2020, every listed stock after), its long table of facts, its yearly-refit neural scores, and the disclosure titles of lab events."""
import sys, pathlib, warnings, glob
sys.dont_write_bytecode = True; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; R19 = ME.parents[1] / "round19"; ROOT = ME.parents[3]; D = ME / "data/np"; D.mkdir(parents=True, exist_ok=True)
f32 = lambda a: np.asarray(a, "float32")


def main():
    z = np.load(R19 / "ml_idx/data/px.npz"); idx = pd.DatetimeIndex(z["idx"]); i0 = idx.searchsorted(pd.Timestamp("2006-01-01")); U = z["U"]; col = np.where(U[i0:].any(0))[0]; T, N = U.shape
    cut = lambda a: a[i0:][:, col] if a.ndim == 2 else a[i0:]
    save = lambda n, a: np.save(D / f"{n}.npy", np.ascontiguousarray(cut(np.asarray(a))))
    np.save(D / "idx.npy", idx[i0:].to_numpy()); np.save(D / "cols.npy", z["cols"][col]); np.save(D / "sec.npy", z["sec"][col]); save("X", f32(z["X"])); save("br", f32(z["br"]))
    for k in ("O", "H", "L", "R", "tick", "ara", "nosell", "v20", "tr", "U"): save(k, z[k])
    C = z["Cf"]; save("C", C); Cf = pd.DataFrame(C); H, L = z["H"], z["L"]; pc = Cf.shift(1).to_numpy(); tr = pd.DataFrame(np.fmax(H - L, np.fmax(abs(H - pc), abs(L - pc)))); del H, L
    a14 = tr.ewm(alpha=1 / 14, min_periods=14, ignore_na=True).mean().to_numpy("float32"); a22 = tr.ewm(alpha=1 / 22, min_periods=22, ignore_na=True).mean().to_numpy("float32"); save("a14", a14); save("a22", a22); del tr
    save("h22", f32(Cf.rolling(22, min_periods=20).max()))
    for n in (50, 100, 200): save(f"ma{n}", f32(Cf.rolling(n, min_periods=int(.9 * n)).mean()))
    save("hi", f32(Cf / Cf.rolling(250, min_periods=200).max())); r = f32(Cf / Cf.shift(1) - 1); save("r", np.nan_to_num(r)); save("r5", f32(Cf / Cf.shift(5) - 1)); save("m252", f32(Cf / Cf.shift(252) - 1)); save("vol60", f32(pd.DataFrame(r).rolling(60, min_periods=45).std()))
    # trend state: breadth among liquid stocks and residual momentum (250 to 10 sessions back, market out, over residual volatility)
    ma50 = f32(Cf.rolling(50, min_periods=45).mean()); lq = U & np.isfinite(ma50); save("brl", f32((lq & (C > ma50)).sum(1) / np.maximum(lq.sum(1), 1)))
    X = pd.Series(z["X"]); m = X.pct_change().fillna(0); R = pd.DataFrame(r); mm = m.rolling(250).mean().to_numpy()[:, None]; vm = m.rolling(250).var(ddof=0).to_numpy()[:, None]
    b = (R.mul(m, axis=0).rolling(250, min_periods=200).mean() - R.rolling(250, min_periods=200).mean() * mm) / vm; rs = R.rolling(240, min_periods=200).sum().shift(10) - b.shift(0) * m.rolling(240).sum().shift(10).to_numpy()[:, None]
    e = R - b.mul(m, axis=0); save("trs", f32(rs / e.rolling(120, min_periods=100).std())); del b, rs, e, R
    q = pd.read_parquet(R19 / "ml_idx/data/long.parquet", columns=["i", "j", "smooth"]); I, J = q.i.to_numpy(), q.j.to_numpy()
    def wide(s): W = np.full((T, N), np.nan, "float32"); W[I, J] = s; return W
    pct = lambda W: pd.DataFrame(W).rank(axis=1, pct=True).to_numpy("float32")
    sm = pct(wide(q.smooth)); save("rsm", sm); pred = lambda n: pct(wide(np.load(R19 / f"ml_idx/data/pred_n_{n}.npy")))
    A = 0.
    for n in ("x20", "x60", "x120", "tr", "trm", "x60m"): A = A + pred(n) / 6
    save("netm", A); save("netsm", .75 * A + .25 * sm)
    for n in "x60s x60b x60e4 x60e16 x60w8 r20 r60 t60".split(): A = A + pred(n) / 6
    save("neta", A * 6 / 14); B = 0.
    for n in ("x20", "x60", "x120", "tr", "trm", "x60m"): B = B + pct(wide(np.load(R19 / f"ml_idx/data/pred_s2_{n}.npy"))) / 6          # the lab's second set of nets: other seeds and training days
    save("nets2", .75 * B + .25 * sm)
    print("stocks", len(col), "sessions", T - i0, idx[i0].date(), idx[-1].date(), "first neural score", idx[np.isfinite(A).any(1).argmax()].date())


def events():
    """Entry flags E_P, E_S, E_H (1 on the close before the buying open) and exit flags X_S, X_H, by round 19's reviewed rules (review_events/idx.py)."""
    sys.path.insert(0, str(R19 / "review_events")); import idx as ev
    m, a = ev.load(), ev.feed(); idx, cols = pd.DatetimeIndex(np.load(D / "idx.npy")), np.load(D / "cols.npy"); pos = {c[4:]: j for j, c in enumerate(cols)}; Dt = m["close"].index
    for nm, s in (("P", ev.sigP(m, a)), ("Pg", ev.sigP(m, a, gate=True)), ("S", ev.sigS(m, a)), ("H8", ev.sigH(m, .08)), ("H10", ev.sigH(m, .10))):
        E, X = np.zeros((len(idx), len(cols)), "uint8"), np.zeros((len(idx), len(cols)), "uint8"); n = 0
        for i, c, k, x in s:
            if c not in pos: continue
            t = idx.searchsorted(Dt[i]); n += 1; E[t - 1, pos[c]] = 1
            if x < len(Dt): X[max(idx.searchsorted(Dt[x]) - 2, t), pos[c]] = 1
        np.save(D / f"E_{nm}.npy", E); np.save(D / f"X_{nm}.npy", X); print(nm, "signals", len(s), "in the panel", n, "from", Dt[min(q[0] for q in s)].date())


if __name__ == "__main__": main(); events()
