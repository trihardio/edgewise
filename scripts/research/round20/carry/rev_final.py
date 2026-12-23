"""Final reverse carry book, $20,000 account, loan limits, 37 bps slippage a side: trades for the OKX replay, returns_reverse_carry.csv, and a fixed split with the main book."""
import numpy as np, pandas as pd, eng as E, rev2 as R, rev4
tb = R.tb; T = pd.Series(tb, E.IDX); PICK = {2025: (1, 5, 5, 0, .005), 2026: (1, 5, 5, .5, .01)}
if __name__ == "__main__":
    R.okx(); q = pd.read_csv(E.D / "okx_quota.csv").set_index("coin").quota; B = rev4.arrays(rev4.open_market()); B["slip"] = np.full(len(B["coin"]), 3.7e-3)
    B["vol"] = np.stack([(E.P("spot", "o")[c] * q.get(c, 0.0)).to_numpy() for c in B["coin"]], 1).astype(np.float32) / .01
    r, L, two = [], [], []
    for y, (a, sl, h, lv, bf) in PICK.items():
        log = []; s = R.sig(B, ("okx",), a); r.append(E.run(B, s, tb, R.START, R.END, slots=sl, hold=h, leave=lv, buf=bf, aum=2e4, log=log)[0][str(y)])
        two.append(E.run(B, s, tb, R.START, R.END, slots=2, gross=.4, hold=h, leave=lv, buf=bf, aum=2e4)[0][str(y)])
        t = pd.DataFrame(log, columns="pair a b net w".split()); L.append(t[t.a.dt.year == y])
    x = pd.concat(r); two = pd.concat(two); t = pd.concat(L).reset_index(drop=True); t["coin"] = t.pair.str.split(":").str[0]; t.to_parquet(E.D / "rev_trades_final.parquet")
    pd.DataFrame({"date": x.index.date, "ret": x.round(8).to_numpy()}).to_csv("returns_reverse_carry.csv", index=False); R.line("reverse, $20,000", x)
    dd = (1 + x).cumprod(); dd = dd / dd.cummax() - 1
    print("trades", len(t), "coins", t.coin.nunique(), "entry days", t.a.nunique(), "win %", round((t.net > 0).mean() * 100, 1), "mean net %", round(t.net.mean() * 100, 2), "median", round(t.net.median() * 100, 2), "worst", round(t.net.min() * 100, 2), "best", round(t.net.max() * 100, 1), "days", round((t.b - t.a).dt.days.mean(), 1), "longest under water", int((dd < -1e-9).astype(int).groupby((dd >= -1e-9).cumsum()).sum().max()))
    m = pd.read_csv("returns_small_coin_carry.csv", parse_dates=["date"]).set_index("date").ret.tz_localize("UTC").reindex(x.index); e = T.reindex(x.index)
    print("correlation with the main book, daily, weekly", round(m.corr(x), 2), round(m.resample("W").sum().corr(x.resample("W").sum()), 2)); R.line("main book, 2025-26", m)
    R.line("60% main + 40% reverse", .6 * (m - e) + (two - e) + e)
    e_ = (x - e).to_numpy(); rng = np.random.default_rng(1); k = [np.concatenate([np.arange(s, s + 30) % len(e_) for s in rng.integers(0, len(e_), 13)])[:365] for _ in range(5000)]
    y = np.array([(1 + x.to_numpy()[i]).prod() - 1 for i in k]) * 100; print("a year drawn from 30-day blocks, % 5/50/95", np.percentile(y, [5, 50, 95]).round(1), "chance under T-bills", round(np.mean([e_[i].sum() < 0 for i in k]), 3))
