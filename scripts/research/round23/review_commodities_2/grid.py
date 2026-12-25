"""One run is luck of rounding: average 28 books and bands, two weight sets, three cost sets, with and without the two contracts that do not trade."""
from my import *
import my
ry = pd.read_csv(M19 / "meta.csv").set_index("i").ryr[N]; hs = pd.Series(dict(CRUDE_W=.5, HEATOIL=4, GASOILINE=4, GAS_US=1, GOLD=.25, COPPER=1.25, CORN=1.25, WHEAT=1.25, SOYBEAN=1.25, SOYMEAL=1, SOYOIL=.6)) + .85
SET = {"lab costs": (hs, ry), "lab costs, front rolls": (hs, ROLLS), "two ticks wide, front rolls": (SIDE, ROLLS)}
L = pd.read_parquet(H.parent / "commodities_2/data/small_40k.parquet").ret["2005":]; print("lab 40k", *st(L)); f = pd.read_csv(H.parent / "commodities_2/returns_mix_small_contracts.csv", index_col=0, parse_dates=True).ret
b = pd.read_parquet(H.parent / "commodities_2/data/small_100k.parquet").ret; print("handed-in csv equals the 100k book:", float((f - b.reindex(f.index)).abs().max()), "40k:", float((f - L.reindex(f.index)).abs().max()))
def go(W, S, r, setn, K_=40000., band=.6, k=1., start="1995"): my.SIDE, my.ROLLS = SET[setn]; return dollars(contracts(W, S, K_, band), S, r, K_, k, start=start)[0]
rows = []; R = {}
for who in ("lab", "mine"):
    B, r = families(who); X = mix(B, r); S = size_const(r)
    for nm, G in (("11 goods", N), ("9 goods, no MHO MRB", [c for c in N if c not in ("HEATOIL", "GASOILINE")])):
        W = scale(X[G], r[G]).reindex(columns=N).fillna(0); y = go(W, S, r, "lab costs"); R[who, nm] = y
        print(who, nm, "one run at lab costs", *st(y["2005":]), "| corr with lab 40k", round(y.corr(L), 3), "| 1995-2004", round(sh(y[:"2004"]), 2)); fr = (W.shift(2) * r[N]).sum(axis=1); print("   fractions no cost 95-04", round(sh(fr["1995":"2004"]), 2), "05on", round(sh(fr["2005":]), 2))
        for sn in SET:
            ys = pd.DataFrame({(K_, bd): go(W, S, r, sn, K_, bd) for K_ in range(30000, 65000, 5000) for bd in (.5, .6, .75, 1.)}); s = ys.apply(lambda y: pd.Series(dict(sr=sh(y["2005":]), all95=sh(y), s04=sh(y[:"2004"]), s10=sh(y["2010":]), s18=sh(y["2018":]), s22=sh(y["2022":]), cagr=st(y["2005":])[0]["cagr"], dd=st(y["2005":])[0]["dd"])))
            print("   ", sn, "28 runs mean", s.mean(axis=1).round(2).to_dict(), "sr range", s.loc["sr"].min().round(2), s.loc["sr"].max().round(2)); R[who, nm, sn] = ys
pd.to_pickle(R, H / "data/grid.pkl")
