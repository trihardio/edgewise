"""Own the chain whose money and trading are growing: baskets of each chain's coins (home chain is a fact fixed at launch, coins join when Binance lists them, dead ones stay), ranked by stablecoins on the chain,
value locked beyond the coin's own price, and DEX volume. Chain figures of day d trade at 00:00 of d+2."""
import numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from lib import D, H, st, yr, log, ex_best
from coins import spot, rets, L, T
import pyarrow.parquet as pq
ECO = {"Ethereum": "ETH UNI AAVE MKR COMP CRV LDO SNX 1INCH SUSHI YFI BAL ENS PENDLE ENA EIGEN ETHFI RPL SSV COW SKY FXS CVX LQTY PEPE SHIB FLOKI ONDO LRC REN UMA BNT KNC ALCX DYDX TRU PERP BADGER ANT OMG ZRX MORPHO LPT GRT RSR PEOPLE",
       "Solana": "SOL RAY JTO JUP PYTH BONK WIF BOME PNUT ACT IO ORCA TNSR KMNO TRUMP FIDA SRM W RENDER HNT PENGU LAYER PUMP ME COPE STEP", "BSC": "BNB CAKE XVS ALPACA BAKE BURGER TWT SFP BSW TKO DODO AUTO LISTA THE FORM TST BMT MUBARAK BROCCOLI714 TUT EPIC ASTER 1000CHEEMS HOOK CHESS FOR BEL GAL DEGO",
       "Arbitrum": "ARB GMX MAGIC RDNT PENDLE_ GNS XAI", "Avalanche": "AVAX JOE QI GUN", "Polygon": "MATIC POL QUICK GHST VOXEL", "Tron": "TRX JST SUN BTT BTTC WIN NFT", "Sui": "SUI CETUS DEEP WAL NS HAEDAL BLUE", "Base": "VIRTUAL KAITO COOKIE AVNT ZORA", "Optimism": "OP VELODROME", "Fantom": "FTM S BIFI",
       "Terra Classic": "LUNA LUNC MIR ANC", "Near": "NEAR AURORA", "Aptos": "APT", "Injective": "INJ", "Sei": "SEI", "Ton": "TON NOT DOGS HMSTR CATI", "Cardano": "ADA", "Celo": "CELO", "Hyperliquid L1": "HYPE", "Starknet": "STRK", "Cronos": "CRO", "Polkadot": "DOT GLMR ASTR ACA KSM", "Osmosis": "OSMO ATOM", "Algorand": "ALGO", "Hedera": "HBAR", "Stacks": "STX ALEX", "Berachain": "BERA", "Mantle": "MNT", "zkSync Era": "ZK"}
have = set(pq.ParquetFile(T / "spotx_close.parquet").schema_arrow.names); E = {k: [x + "USDT" for x in v.split() if x + "USDT" in have] for k, v in ECO.items()}; E = {k: v for k, v in E.items() if v}; U = sorted({c for v in E.values() for c in v} | {"BTCUSDT"})
o, c, q = spot(U); r = rets(o, c); liq = q.rolling(30, min_periods=15).median().shift(1); live = (liq > 5e5) & r.notna() & (c.rolling(40).count().shift(1) >= 30); idx = c.index[c.index >= "2020-06-01"]
R19 = H.parents[1] / "round19/frontier/data"; NAT = {k: "binance:" + v[0] for k, v in E.items()}; NAT.update({"Polygon": "binance:POLUSDT", "Fantom": "binance:SUSDT", "Terra Classic": "binance:LUNCUSDT"})
def r19(n):
    f = pd.read_parquet(R19 / f"{n}.parquet"); f.index = f.index.tz_localize(None).astype("datetime64[ns]"); return pd.DataFrame({k: f[v] for k, v in NAT.items() if v in f}).astype(float)
S, V = r19("ll_stable"), r19("ll_tvl"); X = pd.read_parquet(D / "ll_dex_chain.parquet"); X.index = X.index.astype("datetime64[ns]"); s2 = pd.read_parquet(D / "ll_stable_chain.parquet"); s2.index = s2.index.astype("datetime64[ns]")
for k in s2: S[k] = s2[k].reindex(S.index)
print("chains with stable", S.shape[1], "tvl", V.shape[1], "dex", X.shape[1]); B = pd.DataFrame({k: r[v].where(live[v]).mean(axis=1) for k, v in E.items()}).reindex(idx); n = pd.DataFrame({k: live[v].sum(axis=1) for k, v in E.items()}).reindex(idx); print("chains with coins", B.notna().sum(axis=1).groupby(idx.year).mean().round(0).to_dict()); BI = (1 + B.fillna(0)).cumprod().where(B.notna())
S, V, X = (f.reindex(index=idx, columns=B.columns).where(lambda z: z > 0) for f in (S, V, X)); P = pd.DataFrame({k: c[v[0]] for k, v in E.items()}).reindex(idx); x7 = X.rolling(7, min_periods=5).mean(); F = {}
for w in (7, 30, 90): F[f"stable_g{w}"] = L(S).diff(w); F[f"tvl_real_g{w}"] = L(V).diff(w) - .6 * L(P).diff(w); F[f"px_g{w}"] = L(BI).diff(w)
for a, b in ((7, 30), (7, 90), (30, 90)): F[f"dex_x{a}_{b}"] = L(X.rolling(a, min_periods=5).mean() / X.rolling(b, min_periods=b // 2).mean())
sh = x7.div(x7.sum(axis=1), axis=0)
for w in (7, 30): F[f"dex_share_g{w}"] = L(sh).diff(w)
F["dex_per_tvl"] = L(x7 / V); F["dex_per_tvl_g30"] = L(x7 / V).diff(30); F["stable_per_tvl"] = L(S / V); rk = lambda z: z.where(B.notna()).rank(axis=1, pct=True)  # noqa: E731
F["mix_flow"] = rk(F["stable_g30"]) + rk(F["dex_x7_30"]) + rk(F["tvl_real_g30"]); F["mix_flow_px"] = F["mix_flow"] + rk(F["px_g30"]); ok = (S > 3e7) | (V > 3e7)
bt = (c.BTCUSDT > c.BTCUSDT.rolling(100).mean()).shift(1).reindex(idx).fillna(False); ew = B.mean(axis=1).fillna(0); print("equal weight chains", st(ew["2021":]), yr(ew["2021":]), "| with BTC trend", st((ew * bt)["2021":]), yr((ew * bt)["2021":])); rows, Z = [], {}
for k, f in F.items():
    g = f.where(B.notna() & ok).shift(1 if k.startswith("px") else 2); p = g.rank(axis=1, ascending=False); m = g.notna().sum(axis=1)
    for top in (3, 5):
        for hold in (7, 14):
            w = (p <= top) * 1.; w = w.div(w.sum(axis=1), axis=0).fillna(0); w[m < 6] = 0; w = w.rolling(hold).mean().fillna(0); lo = (p.rank(axis=1, ascending=False) <= top) * 1.; lo = lo.div(lo.sum(axis=1), axis=0).fillna(0); lo[m < 6] = 0; lo = lo.rolling(hold).mean().fillna(0)
            a = (w * B.fillna(0)).sum(axis=1) - .003 * w.diff().abs().sum(axis=1); b = (lo * B.fillna(0)).sum(axis=1) + .003 * lo.diff().abs().sum(axis=1); ls = ((a - b) / 2)["2021":]; wg = w.mul(bt, axis=0); lg = ((wg * B.fillna(0)).sum(axis=1) - .003 * wg.diff().abs().sum(axis=1))["2021":]; h = ls.index[len(ls) // 2]
            nm = f"{k}_top{top}_h{hold}"; Z[nm] = lg; rows.append(dict(name=nm, **st(ls), h1=st(ls[:h])["sh"], h2=st(ls[h:])["sh"], ex=st((a - ew)["2021":])["sh"], gated=st(lg)["cagr"], gsh=st(lg)["sh"], note=yr(lg)))
t = pd.DataFrame(rows); log("chain ecosystems", rows); t["sig"] = t.name.str.replace(r"_top.*", "", regex=True); print(len(t)); print(t.groupby("sig")[["sh", "h1", "h2", "ex", "gated", "gsh"]].median().round(2).sort_values("sh").to_string()); b = t.sort_values("gsh"); print(b[["name", "sh", "gated", "gsh", "note"]].tail(3).to_string(index=False, header=False))
Z = pd.DataFrame(Z); C = Z[[k for k in Z if not k.startswith("px") and "_px" not in k]]
for lab, G in (("chain figures", C), ("price only", Z[[k for k in Z if k.startswith("px")]])):
    out = [G.loc[G.index.year == Y, (G[G.index.year < Y].mean() / G[G.index.year < Y].std()).astype(float).nlargest(5).index].mean(axis=1) for Y in range(2022, 2027)]; z = pd.concat(out); print("rolling 2022 on,", lab, st(z), yr(z), "ex best", ex_best(z))
z = (ew * bt)["2022":]; print("all chains with BTC trend 2022 on", st(z), yr(z))
