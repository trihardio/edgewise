"""The buy list: commodities on which nearly all families of facts say buy, each bought at the next close and held 60 trading days, a sixtieth of the list renewed each day (so every start day counts the same). No sells."""
from votes import *
from final import show, green, FAMS
def share(S): ks = list(S); A = np.stack([np.sign(S[k].fillna(0).to_numpy()) for k in ks]); act, net = (A != 0).sum(axis=0), A.sum(axis=0); ix, cols = S[ks[0]].index, S[ks[0]].columns; return pd.DataFrame(np.where(act >= 3, net / np.maximum(act, 1), np.nan), ix, cols)
def lst(f, r, hold): v = vol(r).reindex(f.index)[f.columns]; return (f.astype(float) / v).replace([np.inf, -np.inf], np.nan).fillna(0).rolling(hold, min_periods=1).mean()      # risk weight fixed on the day of the pick, tranches averaged
def west_run(W, r, cost, k=1.): return run(W, r, cost, k)
def fit(W, runner, cap=1., target=.10, ann=252):
    y = runner(W, 0); v = (y.rolling(60, min_periods=30).std() * np.sqrt(ann)).clip(lower=.005); q = W.mul((target / v).clip(upper=1e6), axis=0).fillna(0); g = q.abs().sum(axis=1); return q.mul((cap / g).clip(upper=1).where(g > 0, 0), axis=0)
if __name__ == "__main__":
    w, B, r, cost = pd.read_pickle(D / "west3.pkl"); z = Z.cn_panel(); P = pd.read_pickle(D / "pool.pkl"); CP = pd.read_pickle(D / "cn_pool.pkl"); S = {f: follow(CP, {yr: [k for k in sorted([q for q in west_scores(P, yr) if q.split("|")[0] == f], key=west_scores(P, yr).get, reverse=True)[:3]] for yr in range(2019, 2027)}) for f in ("carry", "trend", "front against next", "value")}
    so = {yr: {k.split("|", 1)[1]: sr(live(y2)[:f"{yr - 1}-12-28"]) for k, (W, y, y2) in P.items() if k.startswith("own|") and "stocks" not in k} for yr in range(2019, 2027)}; S["own trend"] = follow(CP, {yr: sorted(s, key=s.get, reverse=True)[:5] for yr, s in so.items()}, "own")
    sw, sc = share(B)["1995":], share(S)["2019-06":].where(z["ok"].reindex(S["trend"].index)["2019-06":]); print("share of days a commodity is on the list: West", round(float((sw > .67).to_numpy().mean()), 2), "China", round(float((sc > .67).to_numpy().mean()), 2)); K = {}
    for nm, s, rr, runner, a in (("West", sw, r, lambda W, k: run(W, r, cost, k), 252), ("China", sc, z["r"], lambda W, k: Z.cn_run(W, z, k), 244)):
        for th in (0., .34, .5, .67, .8):
            for h in (20, 60, 120):
                if h != 60 and th != .67: continue
                q = fit(lst(s > th, rr, h), runner, ann=a); y, y2 = live(runner(q, 1)), runner(q, 2); y2 = y2[y.index[0]:]; log("buy list " + nm, f"agree over {th} hold {h}", y, y2); show(f"{nm} buys, agreement over {th:.2f}, {h} days", y); K[nm, th, h] = (q, y, y2)
        q, y, y2 = K[nm, .67, 60]; print("   2x costs", round(sr(y2), 2), green(y), "size", round(float(q[y.index[0]:].sum(axis=1).mean()), 2), yearly(y)); q = fit(lst(s < -.67, rr, 60) * -1, runner, ann=a); show(f"{nm} sells, same rule", live(runner(q, 1)))
        H = fit(lst(s.notna(), rr, 60), runner, ann=a); h = live(runner(H, 1)); show(f"{nm} holding every commodity, same size rule", h); b = pd.concat([y, h], axis=1).dropna(); be = b.cov().iloc[0, 1] / b.iloc[:, 1].var(); al = b.iloc[:, 0] - be * b.iloc[:, 1]; print("   beta to holding everything", round(be, 2), "what is left a year", round(100 * al.mean() * a, 1), "t", round(al.mean() / al.std() * np.sqrt(len(al)), 1))
        rng = np.random.default_rng(5); L = []
        for i in range(60): p = rng.permutation(s.shape[1]); f = (s > .67).iloc[:, p].set_axis(s.columns, axis=1) & s.notna(); L.append(sr(live(runner(fit(lst(f, rr, 60), runner, ann=a), 1))))
        print("   same lists with the names shuffled, 60 times:", np.round(np.nanpercentile(L, [5, 50, 95, 100]), 2), "real", round(sr(y), 2), flush=True)
    for nm in ("West", "China"): K[nm, .67, 60][1].rename("ret").rename_axis("date").to_csv(Path(__file__).parent / f"returns_{nm.lower()}_buy_list.csv")
    a, b = K["West", .67, 60][1], K["China", .67, 60][1]; j = pd.concat([a, b], axis=1)["2019-06":].fillna(0); print("West and China buy lists: correlation", round(float(j.corr().iloc[0, 1]), 2)); show("both, half each", j.mean(axis=1))
    for nm, s, nmz in (("West", sw, NAME), ("China", sc, Z.CNAME)): t = s.iloc[-1].dropna().sort_values(ascending=False); print(nm, s.index[-1].date(), "buys:", {nmz[c]: round(float(v), 2) for c, v in t[t > .34].items()}, "| avoid:", {nmz[c]: round(float(v), 2) for c, v in t[t < -.67].items()})
