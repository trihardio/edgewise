"""Crowd Fade: stand against the accounts of small traders on up to four exchanges. 720 versions, a choice each January from earlier days only.
A version = which ratios (10 sets), mean over 1, 3, 7 or 14 days, best and worst 10, 20 or 30%, held 3, 7 or 14 days, plain or with the 1-day and 7-day price move taken out."""
import itertools
from crowd import *
SETS = {"B": ["B_ls"], "Y": ["Y_ls"], "Btta": ["B_tta"], "B+Y": ["B_ls", "Y_ls"], "B+Btta": ["B_ls", "B_tta"], "B+Y+Btta": ["B_ls", "Y_ls", "B_tta"], "G": ["G_ls"], "all ls": ["B_ls", "Y_ls", "G_ls", "O_ls"], "all ls+tta": ["B_ls", "Y_ls", "G_ls", "O_ls", "B_tta", "G_tta", "O_tta"], "B+Y+G": ["B_ls", "Y_ls", "G_ls"]}
bj = side / .0015 * .001
P = pd.DataFrame(np.cumsum(np.log1p(np.clip(ret, -.95, 20)), 0)); r1, r7 = (np.nan_to_num(rk((P - P.shift(k)).shift(2)) - .5) for k in (1, 7))      # moves that had ended by 04:00 of day D: known at the fill
def acct_c(W, a, stop=end, k=1.):
    T = stop - a; h = np.zeros(W.shape[1]); out, tn = np.zeros(T), np.zeros(T)
    for i in range(T):
        t = a + i; w = np.where(al[t], W[t], 0); g = (np.abs(w - h) > bj) | ((np.abs(w) < 1e-9) & (h != 0)); q = np.where(g, w, h); e = np.abs(q - h); p = (q * net[t]).sum(); c = k * (e * side).sum(); out[i] = p - c; tn[i] = e.sum(); h = q * (1 + ret[t]) / (1 + p - c)
    return out, tn
def signal(keys, n, neutral):
    z = [rk(sm(-V[q], n)) for q in keys]; m = np.sum([np.isfinite(x) for x in z], 0); s = np.where(m > 0, np.nansum(z, 0) / np.maximum(m, 1), np.nan)
    if not neutral: return s
    y = np.nan_to_num(rk(s) - .5); ok = np.isfinite(s); b1, b7 = (((y * x * ok).sum(1) / np.maximum((x * x * ok).sum(1), 1e-9))[:, None] for x in (r1, r7)); return np.where(ok, y - .5 * (b1 * r1 + b7 * r7), np.nan)
if __name__ == "__main__":
    a = d.searchsorted(pd.Timestamp("2022-01-01")); X = {}; keep = {}
    for nm, keys in SETS.items():
        for n, nt in itertools.product((1, 3, 7, 14), (0, 1)):
            s = signal(keys, n, nt)
            for c in (.1, .2, .3):
                W1 = bk(s, 1, c, .1)
                for h in (3, 7, 14): W = sm(pd.DataFrame(W1), h).to_numpy(); o, tn = acct_c(W, a); X[(nm, n, nt, c, h)] = o.astype(np.float32); keep[(nm, n, nt, c, h)] = tn.mean()
        q = pd.DataFrame({k: v for k, v in X.items() if k[0] == nm}); m = q.mean(axis=1); m.index = d[a:end]; line(f"{nm}: mean of {q.shape[1]}", m if nm != "G" else m["2023-11":])
    A = pd.DataFrame(X, d[a:end]); A.columns = ["|".join(map(str, k)) for k in A]; A.to_parquet(ME / "data/c4.parquet")
    f = lambda i, v: A[[c for c in A if c.split("|")[i] == v]].mean(axis=1)
    for i, vs in ((1, ("1", "3", "7", "14")), (2, ("0", "1")), (3, ("0.1", "0.2", "0.3")), (4, ("3", "7", "14"))): [line(f"  part {i} = {v}", f(i, v)) for v in vs]
    for K in (1, 10, 20, 50):
        out, pk = [], []
        for y in range(2023, 2027):
            p = A[:f"{y - 1}-12-30"]; g = [c for c in A if c.split("|")[0] not in ("G",) or y >= 2025]; t = (p[g].mean() / p[g].std()).nlargest(K).index; pk.append(list(t[:2])); out.append(A.loc[str(y), t].mean(axis=1))
        x = pd.concat(out); line(f"January choice, best {K}", x)
        if K == 20: print(pk); x.to_frame("ret").to_parquet(ME / "data/c4_chain.parquet")
    line("mean of all 720 (separate accounts)", A.mean(axis=1))
