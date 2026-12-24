"""Do grain exports lead the shares that sell to grain farmers? Baskets less the index by beta; placebo industries; time shifts; the yearly choice over the whole family."""
import others as O
from others import *
p2 = pd.read_parquet(D / "px2.parquet"); p2.index = p2.index.astype("datetime64[ns]"); c2 = p2[[c for c in p2 if c.endswith("|Close")]]; c2.columns = [c.split("|")[0] for c in c2]; c2 = c2.dropna(axis=1, how="all")
r2 = c2.apply(lambda s: s.dropna().pct_change()).reindex(SD).clip(-.6, 1.5); O.RS = RS.join(r2[[c for c in r2 if c not in RS]]); RA = O.RS
F = {k: v.astype(float) for k, v in pd.read_pickle(D / "crops.pkl").items()}
BK = dict(fert3=(["CF", "MOS", "NTR"], "SPY"), fert_wide=(["CF", "MOS", "NTR", "IPI", "ICL", "UAN", "LXU", "SQM"], "SPY"), fert3_materials=(["CF", "MOS", "NTR"], "XLB"), machines=(["DE", "AGCO", "CNH", "TITN", "LNN"], "SPY"), machines_industrials=(["DE", "AGCO", "CNH", "TITN", "LNN"], "XLI"), chem=(["FMC", "SMG", "AVD", "CTVA"], "SPY"), suppliers=(["CF", "MOS", "NTR", "IPI", "DE", "AGCO", "CNH", "TITN", "LNN", "FMC", "AVD", "CTVA"], "SPY"), fund_MOO=(["MOO"], "SPY"))
SG = {**{k: F[k].mean(axis=1) for k in ("insp 4w", "insp 13w", "insp 26w", "insp 52w", "blend insp", "sales 13w", "sales 26w", "shipped 13w", "shipped 26w", "shipped 52w", "owed", "blend all sales", "insp China 26w", "insp not China 26w")}, **{f"insp 26w {c} only": F["insp 26w"][c] for c in ("CORN", "SOYBEAN", "WHEAT", "REDWHEAT")}}
SG = {k: unit(s).reindex(SD).ffill(limit=5) for k, s in SG.items()}; one, bor = pd.DataFrame(.0016, SD, ["x"]), pd.DataFrame(.01 / 252, SD, ["x"])
def bs(names, hedge): return O.basket(names, hedge).replace([np.inf, -np.inf], np.nan).rename("x").to_frame()
def go(f, r, k=1., lag=2): return run(size(f.rename("x").to_frame(), ret=r), k=k, lag=lag, ret=r, cost=one, hold=bor)
if __name__ == "__main__":
    R = {b: bs(*a) for b, a in BK.items()}; P = {}
    for b, r in R.items():
        o = []
        for s, f in SG.items(): y, y2 = test("farm suppliers", f"{s} to {b}", f.rename("x").to_frame(), ret=r, cost=one, hold=bor, quiet=True); P[(b, s)] = (y, y2); o.append(f"{s}:{sr(live(y)):.2f}")
        print(b, str(live(y).index[0])[:4], " ".join(o), flush=True)
    f = SG["insp 26w"]
    for b in ("fert3", "machines", "suppliers"): y, y2 = P[(b, "insp 26w")]; show(b, y, go(f, R[b], 0), y2); L = live(y); print("   ", " ".join(f"{str(a)[2:]}:{100 * g.sum():.0f}" for a, g in L.groupby(L.index.year)), "| later fills", {l - 2: round(sr(live(go(f, R[b], lag=l))), 2) for l in (3, 7, 12, 22)})
    print("names", {n: round(sr(live(go(f, bs([n], "SPY")))), 2) for n in ("CF", "MOS", "NTR", "IPI", "ICL", "UAN", "LXU", "SQM", "YAR.OL", "SDF.DE", "DE", "AGCO", "CNH", "TITN", "LNN", "ALG", "VMI", "FMC", "SMG", "AVD", "CTVA", "AGM", "TTC") if n in RA})
    pl = [n for n in ("XLB XLE XLK XLF XLV XLU XLP XLY XLI XRT KBE XHB ITB IBB IYT OIH CAT CMI PCAR TEX HOG OSK UFPI WY IP GLT EMN LYB HUN CE OLN CC NUE STLD CMC CLF UNP CSX NSC ODFL JBHT WERN KNX TSN HRL CALM GBX TRN WAB SLB HAL VLO PSX MPC GVA K DBA CORN SOYB WEAT").split() if n in RA]
    q = pd.Series({n: sr(live(go(f, bs([n], "SPY")))) for n in pl}); print("placebo names", len(q), "median", round(q.median(), 2), "sd", round(q.std(), 2), "top", q.nlargest(8).round(2).to_dict(), "share above 0.6:", round((q > .6).mean(), 2))
    rng = np.random.default_rng(5); ks = rng.integers(300, len(SD) - 300, 200); sh = {b: [sr(live(go(pd.Series(np.roll(f.to_numpy(), k), SD), R[b])[f"{live(P[(b, 'insp 26w')][0]).index[0].year}":])) for k in ks] for b in ("fert3", "machines", "suppliers")}
    print("time shifts, 50/95/99/100%", {b: np.round(np.nanpercentile(v, [50, 95, 99, 100]), 2).tolist() for b, v in sh.items()})
    # yearly choice over the family: any basket, any signal, best third on 2x-cost Sharpe so far
    for nm, bl in (("suppliers family", list(BK)), ("without MOO and duplicates of hedge", ["fert3", "fert_wide", "machines", "chem"])):
        Y = pd.DataFrame({k: v[0] for k, v in P.items() if k[0] in bl}); Y2 = pd.DataFrame({k: v[1] for k, v in P.items() if k[0] in bl}); o = pd.Series(0., SD); o2 = o.copy(); pk = {}
        for yr in range(2001, 2027):
            z = Y2[:f"{yr - 1}-12-28"]; z = z.where(z != 0); s = (z.mean() / z.std())[(z.count() > 700)]; g = s[s > 0].nlargest(int(np.ceil(len(s) / 3))).index; pk[yr] = [str(x) for x in g[:3]]
            if len(g): o[str(yr)] = Y.loc[str(yr), g].mean(axis=1); o2[str(yr)] = Y2.loc[str(yr), g].mean(axis=1)
        L = live(o); print(nm, "rolling:", stat(L), "2x", round(sr(o2[L.index[0]:]), 2), "| 01-09", round(sr(L[:"2009"]), 2), "10-17", round(sr(L["2010":"2017"]), 2), "18-26", round(sr(L["2018":]), 2), "23-26", round(sr(L["2023":]), 2), {k: pk[k] for k in (2005, 2015, 2026)}); print("   ", " ".join(f"{str(a)[2:]}:{100 * g.sum():.0f}" for a, g in L.groupby(L.index.year)))
