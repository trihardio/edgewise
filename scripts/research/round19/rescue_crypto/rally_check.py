"""Is it the bounce, the downtrend, or just being short alts against BTC? Half the account short, half long BTC (gross 1x)."""
import rally as Q
from common import *
import trades_book as T
import book as BK
pd.set_option("display.width", 220)
rng = np.random.default_rng(1)
S = lambda r, a="2020-07": T.stat(r * .5, a)
def show(nm, r, **k): print(f"{nm:46s}", {a: (b if isinstance(b, str) else round(float(b), 2)) for a, b in {**S(r), **k}.items()}, flush=True)
if __name__ == "__main__":
    R = pd.DataFrame(pd.read_pickle(DATA / "rally_R.pkl")); ens = R.mean(axis=1); show("ensemble of all 108", ens)
    main = Q.signals(60, 200, 40); r0 = Q.book(main, 336); show("60/200/top40/14d", r0)
    show("  same, no hedge", Q.book(main, 336, hedge=0)); show("  entry 4h later", Q.book(main.assign(e=np.minimum(main.e + 4, Q.N - 2)), 336))
    show("  entry 24h later", Q.book(main.assign(e=np.minimum(main.e + 24, Q.N - 2)), 336))
    show("mirror twin: dip buy in uptrend, long hedged", Q.book(Q.signals(60, 200, 40, "L"), 336, sd=1))
    show("mirror twin shorted", Q.book(Q.signals(60, 200, 40, "L"), 336, sd=-1))
    for nm, x in (("downtrend, any 4h bar", Q.signals(60, 200, 40, trig=False)), ("uptrend, any 4h bar, short", Q.signals(60, 200, 40, "L", trig=False)),
                  ("no filter: any coin any bar", pd.concat([Q.signals(60, 200, 40, trig=False), Q.signals(60, 200, 40, "L", trig=False)]).sort_values(["e", "rank"]))):
        z = []
        for s in range(12):
            y = x.sample(n=len(main), random_state=s); y["o"] = rng.random(len(y)); y = y.sort_values(["e", "o"]); z.append(S(Q.book(y, 336)))
        print(f"random {nm:32s} SR {np.mean([v['sr'] for v in z]):.2f} (max {max(v['sr'] for v in z):.2f}) CAGR {np.mean([v['cagr'] for v in z]):.1f}", z[0]["yrs"], flush=True)
    B = BK.Book(seal=None)
    import xs_model as X
    m = (X.rk <= 80); RB = X.xsrank(X.Xb[:, [X.nb.index("taker7"), X.nb.index("fund3")]], m); F = np.full((X.ND, X.NC), np.nan); F[X.di[m], X.ci[m]] = (RB[:, 0] - RB[:, 1])[m]
    fl = B.pnl(X.weights(pd.DataFrame(F, X.days, X.cols), 14)); fl.to_frame("ret").to_parquet(DATA / "flow_ref.parquet")
    print("corr with flow book", round(ens["2021":].corr(fl["2021":]), 2), round(r0["2021":].corr(fl["2021":]), 2), "with BTC", round(r0.corr(B.net["binance:BTCUSDT"]), 2))
