"""Flow Book v2 reads the crowd on Binance only. Same book with the crowd read on Binance, Bybit, Gate and OKX: each fact is the average of its ranks on the exchanges that have it. Everything else of the book is unchanged."""
from held import *
sys.path.insert(0, str(RR / "round19/flowbook")); import core, v2, warnings; warnings.filterwarnings("ignore")
P = core.Panel(); G = core.Sig(P); T, N = len(P.idx), len(P.cols); Q = np.load(ME / "data/crowd.npz", allow_pickle=True); dq = pd.DatetimeIndex(Q["days"]); C = [str(c) for c in Q["C"]]; pc = {c.split(":")[1]: j for j, c in enumerate(P.cols)}; jj = np.array([pc.get(c, -1) for c in C]); ii = P.idx.tz_localize(None).get_indexer(dq); a, b = ii >= 0, jj >= 0
def put(x): y = np.full((T, N), np.nan, np.float32); y[np.ix_(ii[a], jj[b])] = np.asarray(x, np.float32)[np.ix_(a, b)]; return pd.DataFrame(np.where(y > 0, y, np.nan))
Y = pd.read_parquet(ME / "data/bybit_ls.parquet").shift(-1).reindex(dq).to_numpy(); ls = {"Y": put(Y), "G": put(Q["G_ls"]), "O": put(Q["O_ls"])}; tta = {"G": put(Q["G_tta"]), "O": put(Q["O_tta"])}; m = lambda x, n: x.rolling(n, min_periods=max(2, int(n * .7))).mean(); R = G.R
def crowd(top, venues):
    U = P.uni(top, 2e6).to_numpy() & ~np.isnan(R["tk7"]); k = lambda x: core.rk(np.where(U, np.asarray(x), np.nan)); av = lambda z: np.nanmean(z, axis=0)
    f = [av([k(R["ls7"])] + [k(m(ls[v], 7)) for v in venues]), av([k(R["ls_chg"])] + [k(ls[v] / m(ls[v], 30)) for v in venues]), k(R["oi7"]), k(R["oi30"]), av([k(R["tta7"])] + [k(m(tta[v], 7)) for v in venues if v in tta])]
    return np.nan_to_num(core.rk(-np.nanmean(f, axis=0))).astype(np.float32)
def raw(venues):
    G.c = {k: v for k, v in G.c.items() if k[0] != "crowd"}; out = 0
    for top, wt in v2.UNI.items():
        G.c["crowd", top, 2e6] = crowd(top, venues); q_ = 0
        for s in v2.SETS.values():
            S = G(s, top)
            for q in v2.QS: q_ = q_ + core.fifths(P, S, q)
        out = out + wt * q_ / len(v2.SETS) / len(v2.QS)
    return out.to_numpy(float)
if __name__ == "__main__":
    p = panel(); s0 = p["d"].searchsorted(pd.Timestamp("2021-06-01")); d = p["d"][s0:]; tr = p["sh"](p["Z"]["trend"])[s0:]; H = {7: 1 / 4, 14: 1 / 4, 5: 1 / 6, 10: 1 / 6, 20: 1 / 6}; B = {}
    for nm, v in {"Binance only (live)": [], "+ Bybit": ["Y"], "+ Gate": ["G"], "+ Bybit, Gate, OKX": ["Y", "G", "O"]}.items():
        r = raw(v);
        if not v: print("gap to the saved raw targets", np.abs(r - p["Z"]["flow_raw"]).max())
        for k in (1., 2.):
            W = vt(resized([(p["sh"](r)[s0:], K, w) for K, w in H.items()]) + tr, p["cl"][s0:]); x, tn = acct(W, p["ret"][s0:], p["net"][s0:], p["al"][s0:], p["side"], .002, k); x = pd.Series(x, d)["2022":]; B[nm, k] = x; line(f"{nm} {'2x' if k > 1 else ''}", x, B["Binance only (live)", k] if v else None, tn.mean())
