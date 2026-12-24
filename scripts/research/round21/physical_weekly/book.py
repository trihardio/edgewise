"""The book: weekly grain export flows on six futures, rule chosen each January from earlier years only; checks, funds, leverage, with round 20's gas and share-lead parts."""
from roll import *
F0 = {k: v.astype(float) for k, v in pd.read_pickle(D / "crops.pkl").items()}
def six(f): return f.assign(SOYMEAL=f["SOYBEAN"], SOYOIL=f["SOYBEAN"]) if "SOYBEAN" in f else f
F = {k: six(f) for k, f in F0.items()}
if __name__ == "__main__":
    P = pool(F); BM = R0.reindex(DAYS)[["CORN", "SOYBEAN", "WHEAT", "REDWHEAT", "SOYMEAL", "SOYOIL"]]
    for k, (W, y2) in P.items(): y = run(W); log("crop six markets", k, live(y), y2[live(y).index[0]:])
    W, pk = choose(P); Q = scale(W); Q.to_parquet(D / "book_w.parquet"); L = report("BOOK six markets, best third, at most 1x", Q)
    L.rename("ret").rename_axis("date").to_csv(H / "returns_grain_flow.csv")
    print({y: (len(p), p[:3]) for y, p in pk.items() if y in (1996, 2004, 2008, 2012, 2018, 2026)})
    for nm, kw in (("best tenth", dict(share=.1)), ("best half", dict(share=.5)), ("all, no choice", dict(share=1.))): report(nm, scale(choose(P, **kw)[0]))
    for l in (3, 7, 12): print("filled", l - 2, "days later still", round(sr(live(run(Q, lag=l))), 2))
    hold = size(BM.notna().where(BM.notna()).astype(float)); report("hold all six at equal risk, long", scale(hold)); print("correlation with holding", round(L.corr(run(scale(hold))), 2))
    rng = np.random.default_rng(3); sh = []
    for s in range(100):                                                    # the whole signal set moved in time together, the yearly choice repeated
        k = int(rng.integers(400, 8800)); PP = {n: (lambda w: (w, run(w, k=2.)))(pd.DataFrame(np.roll(w0.to_numpy(), k, axis=0), w0.index, w0.columns)) for n, (w0, _) in list(P.items())[s % 3::3]}
        sh.append(sr(live(run(scale(choose(PP)[0])))))
    print("signals moved in time and the yearly choice repeated, 100 times: median, 95%, max", np.round(np.percentile(sh, [50, 95, 100]), 2))
    for i in BM: print("without", i, round(sr(live(run(scale(W.drop(columns=i))))), 2), end="; ")
    print(); y = L; print("t of the mean", round(y.mean() / y.std() * np.sqrt(len(y)), 1), "quarters won", round((y.resample("QE").sum() > 0).mean() * 100), "% of", len(y.resample("QE").sum()), "weeks won", round((y.resample("W").sum() > 0).mean() * 100))
    for x in (1, 2, 3): z = report(f"leverage {x}x cap at {10 * x}% risk", scale(W, target=.10 * x, cap=x)); b = [((1 + pd.Series(z.to_numpy()[rng.integers(0, len(z) - 60, 42)[:, None] + np.arange(60)].ravel())).cumprod()) for _ in range(300)]; print("   chance of losing half within ten years:", np.mean([(e / e.cummax()).min() < .5 for e in b]).round(3))
    px = pd.read_parquet(D / "px.parquet"); px.index = px.index.astype("datetime64[ns]"); E = px[["CORN|Close", "SOYB|Close", "WEAT|Close"]].pct_change(fill_method=None); E.columns = ["CORN", "SOYBEAN", "WHEAT"]; E = E.reindex(DAYS)
    w = Q[["CORN", "SOYBEAN", "WHEAT"]].copy(); w["WHEAT"] += Q.REDWHEAT; w["SOYBEAN"] += Q.SOYMEAL + Q.SOYOIL; w = w["2012":]; c = pd.DataFrame(.0010, w.index, w.columns); bor = pd.DataFrame(0., w.index, w.columns)
    y = run(w, ret=E, cost=c, hold=bor) - (w.shift(2).clip(upper=0).abs().sum(axis=1) * .03 / 252); print("three grain funds instead (0.10% a side, 3% a year borrow):", stat(y), yearly(y)); f = Q["2012":]; print("futures, same days", stat(run(f)))
