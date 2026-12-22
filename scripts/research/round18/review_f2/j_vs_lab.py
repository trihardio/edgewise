"""My trades and daily curve against the lab's."""
from lib import *
o = {}
for w in ("design", "sealed"):
    a = pd.read_csv(HERE / f"out/{w}_trades.csv", parse_dates=["day", "exit"]); b = pd.read_csv(HERE.parent / f"idx_new/out/{w}_F2_trades.csv", parse_dates=["day", "exit"]); x = a.merge(b, on=["code", "day"], how="outer", suffixes=("", "_lab"), indicator=True)
    e = pd.read_csv(HERE / f"out/{w}_eq.csv", index_col=0, parse_dates=True)["eq"].pct_change(); f = pd.read_parquet(RAW / f"{w}_F2.parquet")["eq"].pct_change(); z = pd.concat([e, f], axis=1, keys=["me", "lab"]).dropna()
    o[w] = dict(mine=len(a), lab=len(b), same_code_and_day=int((x._merge == "both").sum()), daily_corr=round(z.corr().iloc[0, 1], 3), first_day=[str(a.day.min().date()), str(b.day.min().date())], only_mine=x[x._merge == "left_only"][["code", "day", "ret"]].astype(str).values.tolist()[:60], only_lab=x[x._merge == "right_only"][["code", "day", "ret_lab"]].astype(str).values.tolist()[:60])
    q = x[x._merge == "both"]; o[w]["same_trade_return_gap_max"] = float((q.ret - q.ret_lab).abs().max()); m = z.groupby(z.index.to_period("M")).apply(lambda d: (1 + d).prod() - 1); o[w]["worst_month_gaps"] = {str(k): v.round(3).tolist() for k, v in m.loc[(m.me - m.lab).abs().nlargest(4).index].iterrows()}
save("vs_lab", o)
for w in o: print({k: v for k, v in o[w].items() if "only" not in k}); print([(c, d[:7], r[:5]) for c, d, r in o[w]["only_mine"]][:14], [(c, d[:7], r[:5]) for c, d, r in o[w]["only_lab"]][:14])
m = prep(panel()); T = clean(m, tables()); S = score(m, *profits(m, T))
for kw in (dict(), dict(lots=False), dict(cap=1e10)):
    print(kw, st(book(m, S, *W1, **kw)[0]), years(book(m, S, *W1, **kw)[0]))
