"""All filing features together: forms, 8-K items, phrases, report structure; with and without price state. Ridge and trees, walk-forward."""
from ml2 import *
def allx(sets=("fcat", "fitem", "fphr", "fdoc", "ftone"), minshare=.002):
    X, nm = [], []
    for s in sets: z = np.load(W / f"{s}.npz"); x = z["X"]; k = (np.nan_to_num(x) != 0).mean(0) > minshare; X.append(x[:, k]); nm += list(z["names"][k])
    return np.column_stack(X), nm
KW = dict(ntree=100, lr=.07, row=.3, col=.3)
if __name__ == "__main__":
    g = pd.read_parquet(W / "grid.parquet"); FE = feemat(); Xs, ns = state(g, FE); X, nm = allx(); print(X.shape, flush=True)
    # target: stock minus IWM up to the stock's last print (a bought company is not a loser), clipped; per date demeaned
    x_ = np.minimum(np.minimum(g.t.values + 64, T), np.maximum(LAST[g.j.values], g.t.values) + 1); y = pd.Series((g.s63.clip(-1, 3) - np.expm1(CI[x_] - CI[g.t.values + 1])).where(g.t + 64 <= T)); y = (y - y.groupby(g.t.values).transform("mean")).clip(-.6, .6).values
    for lab, M, names in (("all", X, nm), ("allp", np.column_stack([X, Xs]), nm + ns)):
        s, u = walk_gbm(g, M, y, 63, **KW); np.save(W / f"s_gbm_{lab}.npy", s); tails(g, s, "gbm " + lab, FE); k = u[-1]; print("   most used:", " ".join(f"{names[i]}:{k[i]}" for i in np.argsort(-k)[:16]), flush=True)
