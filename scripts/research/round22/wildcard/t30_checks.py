"""Last checks: the exit change of the paper book on MEXC, coin flips, dearer costs, without the best weekends, without crypto-linked names."""
from t29_compare import *
from t20_fresh import fix, US
class Mexc(Data):
    def __init__(s):
        P, Q = {}, {}
        for f in sorted((W / "data/mexc").glob("*.parquet")):
            if f.stem in US: x = pd.read_parquet(f).sort_values("time"); x.index = pd.to_datetime(x.time, unit="s"); P[f.stem] = fix(x.open.astype(float), x.close.astype(float)); Q[f.stem] = x.amount.astype(float)
        s.O = pd.DataFrame(P).loc[:"2026-12-23"].asfreq("h"); s.F = s.O * 0; s.v = pd.DataFrame(Q).loc[:"2026-12-23"].asfreq("h").fillna(0).rolling(336, min_periods=72).mean() * 24
if __name__ == "__main__":
    m = Mexc(); m.v *= 2.5   # the rule asks $0.5m; here $0.2m, MEXC is smaller
    a = old(m); line("MEXC: paper rule, US names", a.r); c = old(m, exits=(49, 51, 52)); line("MEXC: out Monday 01, 03, 04", c.r); cmp("", c.r, a.r)
    A, X = All(), Data(); wins = closures("2026-01-28", "2026-12-24"); b = old(A).r; e = old(A, exits=(49, 51, 52)).r
    z = {q: old(A, exits=q).r for q in ((47,), (48,), (49,), (50,), (51,), (52,), (54,), (57,), (60,), (62,), (68,))}; print("paper book, one exit at a time (hours after Saturday 00:00): " + " | ".join(f"{q[0]-48:+d}h {r.mean()*1e4:.0f}bp sharpe {r.mean()/r.std()*52**.5:.2f}" for q, r in z.items()))
    h = COST / 2; o, C, M = rolling(X, wins, fee=h, slip=h); rng = np.random.default_rng(4)
    for lab, r in (("mine rolling", o), ("paper book", b), ("paper book, new exits", e)):
        r = r[r != 0]; f = np.array([(r.values * rng.choice([-1, 1], len(r))).mean() for _ in range(20000)]); print(f"{lab}: coin flip of each weekend as good in {(f >= r.mean()).mean():.1%}; without the best three weekends {((1+r.drop(r.nlargest(3).index)).prod()-1)*100:+.1f}% in total, with them {((1+r).prod()-1)*100:+.1f}%")
    for s in (10e-4, 20e-4, 30e-4, 40e-4, 50e-4): q, _, _ = rolling(X, wins, fee=s / 2, slip=s / 2); line(f"mine rolling, {s*100:.2f}% a side", q)
    CR = [k + "USDT" for k in "MSTR MSTU MSTX MSTZ BMNR COIN CONL CRCL CRCG HOOD MARA RIOT CLSK IREN HUT CIFR WULF SBET GLXY BTBT BITF CORZ STRC HODL IBIT ETHA BITO BITX".split()]; Y = Data(); Y.O = Y.O.drop(columns=[c for c in CR if c in Y.O]); q, _, _ = rolling(Y, wins, fee=h, slip=h); line("mine rolling, no crypto-linked names", q)
    n = pd.concat([trades(X, w, btc=.2).assign(day=w[1]) for w in wins if trades(X, w, btc=.2) is not None]); net = n.side * (n.g - n.fund) - 2 * COST; print(f"simple rule with filter, trades {len(n)}: won {(net>0).mean():.0%}, mean {net.mean()*1e4:+.0f}bp, winner {net[net>0].mean()*1e4:+.0f}, loser {net[net<=0].mean()*1e4:+.0f}, worst {net.min()*100:.1f}%"); wk = o.groupby(o.index.to_period("W")).sum(); print("rolling: green weeks", f"{(wk>0).mean():.0%}", "days with a result won", f"{(o>0).mean():.0%}", "worst", f"{o.min()*100:.2f}%")
