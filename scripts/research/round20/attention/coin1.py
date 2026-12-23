"""Coins, first map: Wikipedia attention. Row d uses views labelled up to d 19:00 UTC (out by 22:06-23:40 UTC); trades at the next 00:00 UTC open."""
import sys; sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np, pandas as pd
ME = Path(__file__).parent; sys.path.insert(0, str(ME.parents[1] / "round19/flowbook")); import lib as L
P = L.Panel(); idx = P.idx.tz_localize(None); print(P.idx[0], P.idx[-1], len(P.cols))
a = pd.concat([pd.read_parquet(f) for f in (ME / "data/wiki_coin.parquet", ME / "data/wiki_coin_extra.parquet") if f.exists()]); V = a.pivot(index="d", columns="id", values="h").reindex(pd.date_range("2015-05-02", idx[-1])).fillna(0).astype(float)
st = pd.read_csv(ME / "data/map_coinwiki.csv").set_index("id")["from"]
alt = {"SHIB": ["1000SHIB"], "PUMP": ["PUMP"], "POL": ["MATIC", "POL"], "LUNA": ["LUNA"], "XNO": ["NANO", "XNO"], "XRP": ["XRP"], "BSV": ["BSV"], "BTG": ["BTG"]}
def feats(V):
    live = (V > 0).rolling(56).sum() >= 50; wk = sum(V.shift(7 * i) for i in range(1, 9)) / 8; F = {}
    F["a1"] = np.log((V + 5) / (wk + 5)); v3 = V.rolling(3).sum(); F["a3"] = np.log((v3 + 10) / (sum(v3.shift(7 * i) for i in range(1, 9)) / 8 + 10))
    v7 = V.rolling(7).sum(); F["a7"] = np.log((v7 + 20) / (V.rolling(56).sum().shift(7) / 8 + 20)); v28 = V.rolling(28).sum(); F["a28"] = np.log((v28 + 50) / (V.rolling(84).sum().shift(28) / 3 + 50))
    F["yoy"] = np.log((v28 + 50) / (v28.shift(364) + 50)); F["lvl"] = np.log(v28 + 1)
    return {k: x.where(live) for k, x in F.items()}
def panelise(F):
    out = {}
    for k, x in F.items():
        y = pd.DataFrame(np.nan, index=P.idx, columns=P.cols)
        for i in x:
            if i.startswith("_") or i == "XRP2": continue
            for b in alt.get(i, [i]):
                c = f"binance:{b}USDT"
                if c in y: y[c] = x[i].reindex(idx).to_numpy()
        out[k] = y
    return out
if __name__ == "__main__":
    F = panelise(feats(V)); n = F["a7"].where(P.uni(400)).notna().sum(axis=1); print("names by year", n.groupby(n.index.year).median().astype(int).to_dict())
    pc = {1: P.c.pct_change(fill_method=None), 7: P.c.pct_change(7, fill_method=None)}; u = P.uni(400); rows = []
    for k, x in F.items():
        S = x.where(u)
        for H in (1, 3, 7, 28):
            for iv in (0, 1):
                T = L.hold(L.fifths(P, S, q=.25, iv=bool(iv), min_names=10), H); r = L.pnl(P, T); g = L.pnl(P, T, k=0); r = r[r.index >= "2020-07-01"]; s = L.stat(r); rows.append((k, H, iv, round(s["sr"], 2), round(L.stat(g[g.index >= "2020-07-01"])["sr"], 2), round(s["cagr"], 1), round(s["dd"]), L.years(r)))
    d = pd.DataFrame(rows, columns="f H iv sr sr0 cagr dd yrs".split()); print(d[d.iv == 1].to_string(index=False)); d.to_csv(ME / "out/coin1.csv", index=False)
