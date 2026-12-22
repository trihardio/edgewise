"""Mirror image on perps: short the K weakest of the top-U coins while the market gate is down. Funding paid or earned."""
import os; os.environ["KIND"] = "perp"
from rot import *
def w_short(U, K, lb, gate, H, tgt, adj):
    if lb not in MOM: MOM[lb] = mom(LBS[lb])
    m = MOM[lb]; u = (M.rank <= U) & (M.age >= 30) & m.notna() & (m < 0)
    if gate != "none": u = u & M.regime(gate)[1].to_numpy()[:, None]
    s = (m / vol if adj else m).where(u); w = (s.rank(axis=1) <= K).astype(np.float32)
    if tgt: w = w * (tgt / (vol * 365**.5)).clip(upper=1).fillna(0)
    return -(w / K).rolling(H, min_periods=1).mean().fillna(0).to_numpy(np.float32)
if __name__ == "__main__":
    G = grid(U=(5, 10, 20, 50, 100), K=(3, 5, 10, 20), lb=("14", "30", "mix", "fast", "slow"), gate=("none", "btc100", "both", "alt50"), H=(1, 7), tgt=(0, .6), adj=(False, True)); G = [g for g in G if g["K"] <= g["U"]]
    X = {str(i): pnl(w_short(**g)).to_numpy(np.float32) for i, g in enumerate(G)}; D = pd.DataFrame(X, index=M.idx); m = pd.DataFrame(G)
    D.to_parquet("data/sw_srot.parquet"); m.to_pickle("data/sw_srot.pkl"); st = [stat(D[i].astype(float)) for i in D]; log("short rotation", [(str(g), s, years(D[i])) for i, (g, s) in zip(D, zip(G, st))])
    print(len(G), "equal", {k: round(float(v), 2) for k, v in stat(D["2022":].mean(axis=1)).items()}, years(D.mean(axis=1)))
    for how in ("mar", "sharpe"):
        for k in (1, 20, 100): x, p = rolling(D, 2022, k=k, how=how); print(how, k, {a: round(float(b), 2) for a, b in stat(x).items()}, years(x))
    Y = (np.exp(np.log1p(D).groupby(D.index.year).sum()) - 1) * 100; Y.columns = m.index
    for ax in "U K lb gate H tgt adj".split():
        for v, g in m.groupby(ax): print(f"{ax}={v!s:6}", " ".join(f"{str(y)[2:]}:{Y.loc[y, g.index].median():+.0f}" for y in Y.index))
