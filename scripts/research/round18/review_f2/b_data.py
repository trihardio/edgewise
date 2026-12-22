"""Data attacks: publication dates, restatements, profit arithmetic, price adjustments, idle days, call-auction signs, order size, cheap ticks."""
from lib import *
m = prep(panel()); T = clean(m, tables()); F = filed(); ttm, dt = profits(m, T); S = score(m, ttm, dt); idx = m["C"].index; o = {}
sel = pd.concat([pd.read_csv(HERE / f"out/{w}_trades.csv", parse_dates=["day", "exit"]).assign(w=w) for w in ("design", "sealed")])
# 1 publication dates: first table month of each statement against its upload time
A = T.drop_duplicates(["code", "fs"]).merge(F, on=["code", "fs"], how="left"); A = A[A.fs >= "2020-12-31"]; dd = {idx[d].to_period("M"): idx[d] for d in days(idx)}
A["use"] = pd.to_datetime((A.m + 1).map(dd)); A = A[A.use.notna()]; A["late"] = A.filed.dt.normalize() >= A.use; A["yr"] = A.use.dt.year
o["statements"] = len(A); o["no_upload_time"] = int(A.filed.isna().sum()); o["uploaded_on_or_after_decision_pct"] = round(100 * A.late[A.filed.notna()].mean(), 2); o["late_by_year"] = (100 * A[A.filed.notna()].groupby("yr").late.mean()).round(1).to_dict()
g = (A.use - A.filed).dt.days; o["days_filed_before_use_pcts_5_50_95"] = g.quantile([.05, .5, .95]).tolist(); A["after_month_end"] = A.filed.dt.normalize() > A.m.dt.end_time.dt.normalize(); o["in_table_but_uploaded_after_its_month_pct"] = round(100 * A.after_month_end[A.filed.notna()].mean(), 2)
# the statement behind each purchase
K = A[["code", "fs", "use", "filed"]].sort_values("use"); b = sel.assign(use=idx[np.maximum(sel.i - 1, 0)]).sort_values("use"); b = pd.merge_asof(b, K, on="use", by="code"); dec = {d: idx[d] for d in days(idx)}; z = np.array(sorted(dec)); b["dec"] = idx[[z[z < i].max() for i in b.i]]
bad = b[b.filed.dt.normalize() >= b.dec]; o["purchases"] = len(b); o["purchases_upload_after_decision"] = len(bad); o["their_mean_return"] = round(100 * bad.ret.mean(), 1); o["other_mean_return"] = round(100 * b.drop(bad.index).ret.mean(), 1); o["late_list"] = bad[["code", "dec", "fs", "filed", "ret"]].astype(str).values.tolist()
o["purchases_no_upload_time"] = int(b.filed.isna().sum())
# the 2025-12 table holds real filing days: does the upload file agree with it?
x = pd.read_parquet(RAW / "ratio_202512.parquet", columns=["code", "fsDate"]); x["d"] = pd.to_datetime(x.fsDate).dt.normalize(); y = x.merge(F[F.fs == "2025-09-30"], on="code"); q = (y.filed.dt.normalize() - y.d).dt.days; o["q3_2025_upload_minus_exchange_filing_day"] = q.describe().round(1).to_dict() | {"same_or_next": round(100 * q.between(-1, 1).mean(), 1)}
o["late_buys_exchange_filing_day_in_2025_12_table"] = {f"{c} {d}": x.set_index("code").d.get(c, "") for c, d, *_ in o["late_list"] if d >= "2025-08"}
# 2 restatements: same statement, later tables; and 12-month profit rebuilt from cumulative figures
G = T.groupby(["code", "fs"]).ttm.agg(["first", "last", "size"]); G = G[G["size"] > 1]; ch = (G["last"] - G["first"]).abs() / G["first"].abs().clip(lower=1); o["restated_between_tables_pct_over_5pct"] = round(100 * (ch > .05).mean(), 2)
c = T.drop_duplicates(["code", "fs"]).set_index(["code", "fs"]); cum = c.cum.to_dict(); oy = pd.DateOffset(years=1); r = []
for (k, fs), v in c.ttm.items():
    if fs.month == 12: z = cum.get((k, fs))
    else: z = cum.get((k, fs), np.nan) + cum.get((k, pd.Timestamp(fs.year - 1, 12, 31)), np.nan) - cum.get((k, fs - oy + pd.offsets.MonthEnd(0)), np.nan)
    r.append((k, fs, v, z))
Q = pd.DataFrame(r, columns=["code", "fs", "ttm", "cumttm"]).dropna(); e = (Q.ttm - Q.cumttm).abs() / Q.cumttm.abs().clip(lower=1); o["ttm_vs_cumulative"] = dict(n=len(Q), within5pct=round(100 * (e < .05).mean(), 1), over20pct=round(100 * (e > .2).mean(), 1)); Q.to_parquet(HERE / "out/cumttm.parquet")
# 3 price adjustment: every reference-price jump inside a holding
L = m["listed"]; ev = []
for t in sel.itertuples():
    f = m["fac"][t.code].iloc[t.i + 1:t.o + 1]
    for d, v in f[f != 1].items():
        s = L[t.code].loc[:d]; n0, n1 = s.iloc[-2], L[t.code].loc[d:].iloc[min(5, len(L[t.code].loc[d:]) - 1)]; ev.append((t.w, t.code, str(d.date()), round(v, 4), round(n1 / n0, 3), round(t.ret, 2)))
o["adjust_events"] = ev; o["fac_events_all"] = int((m["fac"] != 1).sum().sum())
# 4 idle days, call-auction signs, size, ticks
V = m["volume"].fillna(0); idle = [int((V[t.code].iloc[t.i:t.o + 1] == 0).sum()) for t in sel.itertuples()]; o["held_days"] = int((sel.o - sel.i).sum()); o["idle_days"] = int(sum(idle)); o["longest_idle"] = sorted(zip(idle, sel.code), reverse=True)[:5]
op = [((m["open"][t.code].iloc[t.i:t.o + 1] <= 0) & (V[t.code].iloc[t.i:t.o + 1] > 0)).sum() for t in sel.itertuples()]; o["traded_days_without_open"] = int(sum(op))
px = np.array([m["C"][t.code].iloc[t.i] for t in sel.itertuples()]); vi = np.array([m["value"][t.code].iloc[t.i] for t in sel.itertuples()]); vo = np.array([m["value"][t.code].iloc[t.o] for t in sel.itertuples()]); o["entry_price_under_100_pct"] = round(100 * (px < 100).mean(), 1); o["entry_tick_mean_pct"] = round(100 * (tick(px) / px).mean(), 2)
o["order_over_day_value_pct_50_95_max"] = [round(100 * z, 2) for z in np.quantile(sel.cost / vi, [.5, .95, 1])]; o["exit_day_value_mn_p1_p5_50"] = [round(z / 1e6) for z in np.quantile(vo, [.01, .05, .5])]
q = T[T.fs.dt.month.isin([3, 6, 9])].drop_duplicates(["code", "fs"]); ann = q.cum * 12 / q.fs.dt.month; lo = (q.ttm_l - ann).abs() < .01 * ann.abs(); ok = (q.ttm_l - q.ttm_c).abs() < .01 * q.ttm_c.abs(); o["eps_annualised_first_pct"] = {str(k): round(100 * v) for k, v in (lo & ~ok).groupby(q.m).mean().items() if v > .1 and (q.m == k).sum() > 40}
o["purchases_negative_equity"] = int((pd.merge_asof(b[["code", "dec"]].sort_values("dec"), A[["code", "use", "eq"]].rename(columns=dict(use="dec")).sort_values("dec"), on="dec", by="code")["eq"] < 0).sum())
n = json.load(open(ROOT / "data/cache/stock/notations.json"))["items"]; h = sel[(sel.w == "sealed") & (sel.why == "open")].code; o["held_now_on_special_board"] = [c for c in h if "Pemantauan" in str(n.get(c, n.get("IDX:" + c, {})).get("board"))]; o["held_now"] = list(h)
save("data", o); s = json.dumps(o, default=str); print({k: o[k] for k in ("purchases", "purchases_upload_after_decision", "their_mean_return", "other_mean_return", "purchases_no_upload_time", "eps_annualised_first_pct", "purchases_negative_equity", "held_now_on_special_board")})
