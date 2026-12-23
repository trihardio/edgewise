"""Trades of the one-account reverse carry chain: list, concentration, rate levels -> data/rev_trades.parquet"""
import pickle, numpy as np, pandas as pd, eng as E, rev2 as R
def main(pk, B, V, out):
    x, pick = pickle.load(open(E.D / pk, "rb")); L = []
    for y, (a, sl, h, lv) in pick.items():
        log = []; E.run(B, R.sig(B, V, a), R.tb, R.START, R.END, slots=sl, hold=h, leave=lv, log=log)
        t = pd.DataFrame(log, columns="pair a b net w".split()); L.append(t[t.a.dt.year == y].assign(sig=a))
    t = pd.concat(L).reset_index(drop=True); t["coin"] = t.pair.str.split(":").str[0]; t["days"] = (t.b - t.a).dt.days
    for i, r in t.iterrows():
        d = slice(r.a, r.b - pd.Timedelta(days=1)); j = B["coin"].tolist().index(r.coin); ia, ib = E.IDX.get_indexer([r.a, r.b])
        t.loc[i, "fund"] = -E.P("okx", "f")[r.coin][d].sum(); t.loc[i, "borrow"] = R.pay[r.coin][d].sum(); t.loc[i, "rate_in"] = R.known[r.coin][r.a] * 365
        t.loc[i, "gap_in"] = -B["gap"][ia, j]; t.loc[i, "gappnl"] = np.nansum(B["gain"][ia:ib, j] - B["fund"][ia:ib, j])
    t.to_parquet(E.D / out); t["pnl"] = t.net * t.w
    print(len(t), "trades", t.coin.nunique(), "coins", t.a.nunique(), "entry days; win", round((t.net > 0).mean(), 3), "mean net %", round(t.net.mean() * 100, 2), "median", round(t.net.median() * 100, 2), "days held mean", round(t.days.mean(), 1), "coin value", t.w.median())
    print("mean % per trade: funding", round(t.fund.mean() * 100, 2), "borrow", round(t.borrow.mean() * 100, 2), "gap", round(t.gappnl.mean() * 100, 2))
    print("known borrow rate at entry %/yr quantiles", t.rate_in.quantile([.1, .25, .5, .75, .9, 1]).mul(100).round().tolist())
    c = t.groupby("coin").pnl.sum().sort_values(ascending=False); print("share of best 1, 3, 5, 10 coins", [round(c.head(k).sum() / c.sum(), 2) for k in (1, 3, 5, 10)], c.head(8).round(3).to_dict(), c.tail(3).round(3).to_dict())
    m = t.groupby(t.a.dt.to_period("Q")).agg(n=("net", "size"), pnl=("pnl", "sum")); print(m.round(3).T.to_string())
    print(t.nlargest(6, "pnl")[["coin", "a", "days", "net", "fund", "borrow", "gappnl", "rate_in"]].assign(a=lambda d: d.a.dt.date).round(3).to_string(index=False)); print(t.nsmallest(5, "pnl")[["coin", "a", "days", "net", "fund", "borrow", "gappnl", "rate_in"]].assign(a=lambda d: d.a.dt.date).round(3).to_string(index=False))
    r = pd.concat([pd.read_parquet(f).lend.rename("r") for f in (E.D / "borrow").glob("*.parquet")]) / .85; print("all hourly rates %/yr quantiles 50/75/90/95/99/max", r.quantile([.5, .75, .9, .95, .99, 1]).mul(100).round().tolist(), "most common high values", (r[r > 1] * 100).round().value_counts().head(5).to_dict())
if __name__ == "__main__":
    import sys, rev4
    R.okx()
    if len(sys.argv) > 1: main("rev_one_open.pkl", rev4.arrays(rev4.open_market()), ("okx",), "rev_trades_open.parquet")
    else: main("rev_one.pkl", R.arrays(("okx",)), ("okx",), "rev_trades.parquet")
