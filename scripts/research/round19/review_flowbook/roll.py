from rv import *
import sys
ret = pd.read_parquet("data/cells.parquet"); T = pd.read_parquet("data/trend.parquet").to_numpy()
sh = lambda r: r.mean() / r.std() * 365 ** .5
def book(w, layer):
    W = pd.DataFrame(w, idx, cols)
    if "t" in layer: W = W + T
    if "v" in layer: W = voltarget(W)[0]
    return W.to_numpy(), .002 if "v" in layer else 0
LAY = ("", "t", "v", "tv"); years = range(2022, 2027)
chain = {k: np.zeros((len(idx), len(cols)), "float32") for k in LAY + ("pick", "liveR")}; picks = {}; livepast = {}
base = np.zeros((len(idx), len(cols)), "float32")
for y in years:
    cut = pd.Timestamp(f"{y}-01-01", tz="UTC"); past = ret.loc["2020-09":][lambda x: x.index < cut]
    top = past.apply(sh).nlargest(10).index
    w = sum(np.load(S + k + ".npy") for k in top) / 10
    sel = (idx >= cut - pd.Timedelta(days=1)) & (idx < cut.replace(year=y + 1) - pd.Timedelta(days=1))
    sc = {}
    for l in LAY:
        W, b = book(w, l); f = simulate(W, band=b); sc[l] = sh(f.ret[f.index < cut]); chain[l][sel] = W[sel]
    l = max(sc, key=sc.get); picks[y] = l or "none"; chain["pick"][sel] = chain[l][sel]
    print(y, "cells", list(top), "layer", l, {k: round(v, 2) for k, v in sc.items()}, flush=True)
del chain["liveR"]
for k, W in chain.items():
    np.save(S + f"roll_{k or 'none'}.npy", W)
    b = .002 if k == "tv" or k == "v" else 0     # pick: band handled as no band when layer has no vol target
    for cm in (1, 2):
        f = simulate(W, start="2022-01-01", band=b, cmult=cm); 
        if cm == 1: f.to_parquet(f"data/roll_{k or 'none'}.parquet")
        print(k or "none", f"{cm}x cost", stats(f.ret), "gross", round(f.gross.mean(), 2), "fund", round(36500 * f.fund.mean(), 1), "cost", round(36500 * f.cost.mean(), 1), flush=True)
