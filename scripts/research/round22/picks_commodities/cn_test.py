"""China: the same facts on another market. Every version alone, by year, before any choice."""
from combo import *
import china as Z
def cn_pool(z, F, kind, start="2019-06"):
    o = {}; q = [p for p in z["r"] if z["ok"][p].sum() > 120]
    for n, f in F.items():
        f = f[q].where(z["ok"][q]); W = size(f if kind == "own" else rank(f, 10 if kind == "all" else 6, by=Z.CSEC if kind == "group" else None), z["r"][q])[start:]
        o[f"{kind}|{n}"] = (W.astype("float32"), Z.cn_run(W, z, 1.), Z.cn_run(W, z, 2.))
    return o
def cn_signals(z):
    return price_signals(z["raw"].ffill(limit=5), z["r"], z["k"], z["s"])
def cn_line(nm, y, y2, W=None):
    y = live(y); y2 = y2[y.index[0]:]; print(f"{nm[:32]:32s} net{sr(y):6.2f} 2x{sr(y2):6.2f} |" + "".join(f"{sr(g):6.2f}" for a, g in y.groupby(y.index.year)) + (f" turn {W.diff().abs().sum(axis=1).mean() * 244 / max(W.abs().sum(axis=1).mean(), 1e-9):.0f}" if W is not None else ""), flush=True)
if __name__ == "__main__":
    z = Z.cn_panel(); F = cn_signals(z); global_sec = SEC.copy(); SEC.clear(); SEC.update(Z.CSEC); O = own(z["raw"].ffill(limit=5), z["r"], z["k"]); SEC.clear(); SEC.update(global_sec)
    P = cn_pool(z, F, "all") | cn_pool(z, F, "group") | cn_pool(z, O, "own"); pd.to_pickle(P, D / "cn_pool.pkl")
    for n, (W, y, y2) in P.items(): cn_line(n, y, y2, W); y = live(y); log("china " + n.split("|")[0], n.split("|", 1)[1], y, y2[y.index[0]:])
