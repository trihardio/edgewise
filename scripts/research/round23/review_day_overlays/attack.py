"""Day Picks, second pass: costs as the lab charges them, then one fault at a time."""
from book import *
def acct(x, days, mult=1., cap=.04, floor=.027, stop=True, hedge_min=False, loss_x=1., full=False):
    x = x[x.w >= floor]; w = x.w.clip(upper=cap).to_numpy(); e = (x.gs if stop else x.g).to_numpy()
    if full: e = np.where((x.side < 0) & (x.up >= .5), -x.up + x.sday, e)          # nobody sells before the high of the day
    c = mult * .0010 + LOSS * loss_x * x.atr.to_numpy() + mult * 2 * np.clip(.35 - .0035 * w * US / x.px.to_numpy(), 0, None) / US / w
    t = pd.DataFrame(dict(d=x.d.to_numpy(), pl=w * (e - c), s=w * x.side.to_numpy())).groupby("d").sum().reindex(days).fillna(0); h = .0002 * mult * t.s.abs(); return t.pl - (np.maximum(h, mult * .70 / US * (t.s != 0)) if hedge_min else h)
def lines(n, f): return f"{n:44s}" + " ".join(f"{100*(((1+r).prod())**(252/len(r))-1):5.1f}/{sr(r):5.2f}" for r in f)
if __name__ == "__main__":
    lab = pd.read_csv(H.parent / "day_overlays/returns_day_picks_all_us.csv", index_col=0, parse_dates=True).iloc[:, 0]; cal = pd.read_parquet(H / "data/picks.parquet", columns=["d"]).d.drop_duplicates().sort_values(); days = pd.DatetimeIndex(cal); d15 = days[days >= "2015"]; X, ALLV = {}, {}
    for i in range(5):
        p = picks(i); b = p.drop_duplicates(["d", "sym", "side"]).drop(columns=["k", "big", "half", "draw"]); X[i] = weights(p, days).merge(b, on=["d", "sym", "side"]); ALLV[i] = weights(p, days, K=120).merge(b, on=["d", "sym", "side"]); X[i].to_parquet(H / f"data/w_{i}.parquet")
    T = lambda n, S=X, sel=None, frm="2015", **k: print(lines(n, [acct(S[i] if sel is None else S[i][sel(S[i])], d15, **k)[frm:] for i in range(5)]), flush=True)
    print("a year / Sharpe, five draws"); T("lab's costs"); stat(acct(X[0], d15), "draw 0"); z = pd.concat([acct(X[0], d15), lab], axis=1).dropna(); print("corr with the lab's file", round(z.corr().iloc[0, 1], 3))
    T("2x costs", mult=2.); T("2x costs, auction loss doubled too", mult=2., loss_x=2.); T("smallest fee on the SPY order", hedge_min=True); T("same at 2x", hedge_min=True, mult=2.); T("short held through the high", full=True, hedge_min=True); T("no cap, no buy-back", cap=9., stop=False)
    T("no floor, 4% cap", floor=0.); T("floor 1.35%", floor=.0135); T("floor 4%", floor=.04); T("all 120 versions, no floor", ALLV, floor=0.); T("all 120 versions, floor 1%", ALLV, floor=.01)
    T("since 2022", frm="2022"); T("since 2022, 2x", frm="2022", mult=2.); T("shorts", sel=lambda x: x.side < 0); T("longs", sel=lambda x: x.side > 0); T("longs since 2022", sel=lambda x: x.side > 0, frm="2022"); T("Nasdaq half", sel=lambda x: x.half == "nq"); T("NYSE half", sel=lambda x: x.half == "ny")
    x = pd.concat([X[i] for i in range(5)]); x = x[x.w >= .027]; y = x.d.dt.year; print("picks in vanished names, % by year", (100 * x.gone.groupby(y).mean()).round(0).astype(int).to_dict()); print("bps a pick gross: vanished", x.gs[x.gone].groupby(y).mean().mul(1e4).round(0).to_dict()); print("others", x.gs[~x.gone].groupby(y).mean().mul(1e4).round(0).to_dict())
