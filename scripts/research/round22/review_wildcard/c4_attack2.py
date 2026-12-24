"""Attacks on claim 2: filter, late fills, luck, concentration, exposure, thin names; compare with the lab's file."""
from c2_late import *
G = pd.read_pickle(OUT/"c2_grid.pkl"); R, pk = roll(G); I = R.index; rng = np.random.default_rng(0)
def sh(r): return round(r.mean()/r.std(ddof=1)*52.18**.5, 2)
def t_(r): return round(r.mean()/r.std(ddof=1)*len(r)**.5, 2)
if __name__ == "__main__":
    lab = pd.read_csv(ROOT/"round22/wildcard/returns_weekend_snapback_2.csv", parse_dates=["date"]).set_index("date").ret; z = pd.concat([lab.reindex(I), R], axis=1, keys=["lab", "mine"]).fillna(0)
    print("lab file", stat(z.lab), "corr", round(z.corr().iloc[0, 1], 3), "| mine", stat(R), "| lab days not mine", [str(x)[:10] for x in lab[lab != 0].index if x not in I]); print((1e4*z).round(0).astype(int).T.to_string(header=False))
    for f in (True, False): g = G[[c for c in G if c[3] == f]]; print("filter", f, "mean of 100:", stat(g.loc[I].mean(1)), "| share of settings > 0", round((g.loc[I].sum() > 0).mean(), 2), "median Sharpe", round(g.loc[I].apply(sh).median(), 2), "| roll", stat(roll(g)[0]))
    print("mean of all 200", stat(G.loc[I].mean(1))); print("top k", {k: sh(roll(G, k)[0]) for k in (1, 3, 5, 10, 20, 50)}, "warm", {w: sh(roll(G, 5, w)[0]) for w in (4, 6, 8, 12, 20)})
    S = np.array([sh(G.loc[I, [G.columns[q] for q in rng.choice(200, 5, False)]].mean(1)) for _ in range(1000)]); print("random five settings: Sharpe median", np.median(S), "share >= roll", (S >= sh(R)).mean())
    for x in (.005, .01, .015, .02, .03): print("x", x, {(hs, he): sh(G.loc[I, (x, hs, he, True)]) for hs in (11, 15, 19, 21) for he in (1, 3, 6)})
    s, t = run(); s = s.reindex(I); o = R.sort_values(); print("t roll", t_(R), "simple", t_(s), "| roll without best 3", stat(R.drop(o.index[-3:])), [str(d)[:10] for d in o.index[-3:]], "sum best 3", round(100*o[-3:].sum(), 1))
    for nm, k in {"1h later": dict(delay=2), "same hour": dict(delay=0), "worst price of entry hour": dict(fill="worst"), "with the move": dict(sgn=-1), "dv>5m": dict(minv=5e6), "dv>20m": dict(minv=2e7), "dv 1-20m": dict(maxv=2e7), "no fund": dict(fund=False)}.items():
        q = grid(**k); r = roll(q)[0]; u = run(**k); print(nm, "| roll", stat(r), "| simple", stat(u[0][u[0].index.isin(I)]), len(u[1]))
    crypto = "MSTR MSTU BMNR COIN CRCL HOOD SBET MARA RIOT STRC CONL BITF CLSK IREN GLXY".split(); nk = ~np.isin(SY, [c+"USDT" for c in crypto]); print("no crypto stocks", stat(roll(grid(names=nk))[0]), stat(run(names=nk)[0].reindex(I).fillna(0)))
    t = t[t.brk.isin(I)]; t["pl"] = t.w*t.r; b = t.groupby("sym").pl.sum().sort_values(); print("trades", len(t), "win", round(100*(t.r > 0).mean()), "best", (100*b.tail(6)).round(1).to_dict(), "worst", (100*b.head(4)).round(1).to_dict(), "side", (100*t.groupby("side").pl.sum()).round(1).to_dict())
    net = t.groupby("brk").apply(lambda g: (g.w*g.side).sum()); q = [s_ for s_ in ("QQQUSDT", "SPYUSDT") if s_ in eq][0]; j = eq.index(q)
    mk = pd.Series({d: OF[at[pd.Timestamp(d+pd.Timedelta(hours=3), tz="UTC")], j]/OF[at[pd.Timestamp(d-pd.Timedelta(hours=4), tz="UTC")], j]-1 for d in I}).dropna(); bt = pd.Series({d: BO[at[pd.Timestamp(d+pd.Timedelta(hours=3), tz="UTC")]]/BO[at[pd.Timestamp(d-pd.Timedelta(hours=4), tz="UTC")]]-1 for d in I})
    print("net exposure mean", round(net.mean(), 2), "gross", round(t.groupby("brk").w.sum().mean(), 2), q, "corr", round(R.reindex(mk.index).corr(mk), 2), "BTC corr", round(R.corr(bt), 2))
