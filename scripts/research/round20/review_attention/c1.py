"""Coin part from the claim text: 288 versions, yearly best five. Day d signal at 24:00 UTC (views to 19:59), trade at the 00:00 open, returns open to open less funding."""
import re, sys
from rv import *
D17 = RS / "round17/data"; cl = pd.read_parquet(D17 / "close.parquet"); cols = [k for k in cl if k.startswith("binance:")]
mp = pd.concat([pd.read_csv(AT / "map_coinwiki.csv"), pd.read_csv(AT / "map_coin_extra.csv").assign(**{"from": "2015-01-01"})]); v = pd.concat([views([AT / "wiki_coin.parquet"]), views([AT / "wiki_coin_extra.parquet"])], axis=1)
for i, f in mp.drop_duplicates("id").set_index("id")["from"].items():
    if i in v: v.loc[:pd.Timestamp(f) - pd.Timedelta(days=1), i] = np.nan
v["XRP"] = v["XRP"].fillna(0) + v["XRP2"].fillna(0); v["MATIC"] = v["POL"]; v["LUNA2"] = v["LUNC"] = v["LUNA"]; v = v[[c for c in v if c[0] != "_" and c != "XRP2"]]
sym = {k: re.sub(r"^1(000)+", "", k.split(":")[1].removesuffix("USDT")) for k in cols}; use = [k for k in cols if sym[k] in v]
g = lambda n: pd.read_parquet(D17 / f"{n}.parquet").reindex(columns=use).tz_localize(None).reindex(cl.index.tz_localize(None)).astype(float)
O, C, QV = g("open"), g("close"), g("qv"); FP = g("fund_pnl").reindex(columns=use).fillna(0); btc = cl["binance:BTCUSDT"].tz_localize(None)
ret = (O.shift(-1) / O - 1).fillna(C / O - 1) - FP; ret = ret.where(O.notna()).fillna(0); side = np.array([5e-4 + (2e-4 if sym[k] in ("BTC", "ETH", "BNB", "SOL", "XRP") else 1e-3) for k in use])
u = (QV.rolling(30, min_periods=15).median() >= 2e6) & (C.notna().cumsum() >= 30) & C.notna()
r = C.pct_change(fill_method=None); sd = r.rolling(60, min_periods=30).std().shift(1); trig = {"h20": C >= C.rolling(20).max(), "h50": C >= C.rolling(50).max(), "jump": r > 2.5 * sd}; up = (btc > btc.rolling(100).mean()).to_numpy()


def book(A, k=1.0, flat=True):
    """A: active days x coins times cap already applied = target decided at the close of the row; held next day"""
    W = np.vstack([np.zeros(A.shape[1]), A[:-1]]); R = ret.to_numpy(); gross = (W * R).sum(1); prev = np.vstack([np.zeros(W.shape[1]), W[:-1] * (1 + R[:-1])]) / np.r_[1, 1 + gross[:-1]][:, None]
    return pd.Series(gross - k * (np.abs(W - prev) * side).sum(1), C.index)


def grid(R, k=1.0, rnd=None, ths=(.5, .7)):
    out = {}
    for tn, t in trig.items():
        for an, X in R.items():
            for th in ths:
                s = (t & u & (X > th)).to_numpy() if th is not None else (t & u & X.notna()).to_numpy()
                for H in (3, 7, 14):
                    a = pd.DataFrame(s).rolling(H, min_periods=1).max().to_numpy() > 0; a &= C.notna().to_numpy()
                    for b in (0, 1):
                        q = a & up[:, None] if b else a; n = q.sum(1)
                        for cap in (.1, .2): out[f"{tn} {an} {th} H{H} b{b} c{cap}"] = book(q * np.minimum(cap, 1 / np.maximum(n, 1))[:, None], k)
    return pd.DataFrame(out)


if __name__ == "__main__":
    print(len(use), "symbols; not used ids:", sorted(set(v) - {sym[k] for k in use})); 
    v2 = v.reindex(pd.date_range(v.index[0], C.index[-1])); M = {k: pd.DataFrame({s: x[sym[s]] for s in use}).reindex(C.index) for k, x in measures(v2.astype("float64")).items()}
    ok = M["a3"].notna(); R = {k: x.where(u & ok).rank(axis=1, pct=True) for k, x in M.items()}; R["mix"] = (sum(R[k].fillna(.5) for k in M) / 3).where(u & ok).rank(axis=1, pct=True); print("coins a day", (u & ok).sum(axis=1).groupby(C.index.year).median().to_dict())
    G = grid(R)["2020-07":]; G.to_parquet(ME / "data/coin_grid.parquet"); s = G.apply(lambda x: st(x, 365)["sr"]); print(G.shape, "family", s.describe().round(2).to_dict()); print(s.groupby(s.index.str.split().str[1]).mean().round(2).to_dict(), s.groupby(s.index.str.split().str[4]).mean().round(2).to_dict())
    x, pk = chain(G, 2022); line("coins chain", x, 365); print(pk[2022], pk[2024]); line("coins all versions", G.mean(axis=1)["2022":], 365); x2, _ = chain(grid(R, 2.0)["2020-07":], 2022); line("coins 2x", x2, 365); x.to_csv(ME / "data/coin_chain.csv")
    B = grid({"none": ok.where(ok)}, ths=(None,))["2020-07":]; line("no attention, all", B.mean(axis=1)["2022":], 365); line("no attention chain", chain(B, 2022)[0], 365); b = (u & ok).to_numpy() * 1.; b /= np.maximum(b.sum(1), 1)[:, None]; line("hold all coins with article", book(b)["2022":], 365)
