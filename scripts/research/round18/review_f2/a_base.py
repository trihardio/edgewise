"""The rule as written (exchange table, equity / book value as the share count), Rp 100m, 100-share lots, next session's close."""
from lib import *
m = prep(panel()); T = clean(m, tables()); S = score(m, *profits(m, T)); C = m["C"]; o = {}
o["sessions"] = [str(C.index[0].date()), str(C.index[-1].date()), len(C)]; q = S.notna().sum(axis=1); o["ranked_min_median_max"] = [int(q[q > 44].min()), int(q[q > 44].median()), int(q.max())]
for w, (a, b) in dict(design=W1, sealed=W2).items():
    for k in (1., 2.):
        e, t, W = book(m, S, a, b, k=k, log=True); o[f"{w}_{k:.0f}x"] = st(e) | dict(years=years(e), turn=round(e.attrs["turn"], 1), lock_buy_sell=e.attrs["lock"], trades=len(t), dead=int((t.why == "dead").sum()), win=round(100 * (t.ret > 0).mean(), 1), cost_pct_a_year=round(100 * e.attrs["fees"] / e.mean() / (len(e) / 245), 1))
        if k == 1:
            t["day"], t["exit"] = C.index[t.i], C.index[t.o]; t.to_csv(HERE / f"out/{w}_trades.csv", index=False); e.rename("eq").to_csv(HERE / f"out/{w}_eq.csv"); pd.DataFrame(W, index=e.index).to_parquet(HERE / f"out/{w}_weights.parquet")
    X = pd.read_csv(ROOT / "scripts/research/round14/regimes_idx.csv", usecols=["time", "close"]); X.index = pd.to_datetime(X.time).dt.tz_convert(None).dt.normalize(); x = X.close[a:b]; o[f"IHSG_{w}"] = st(x) | dict(years=years(x))
save("base", o); print(json.dumps(o, default=float))
