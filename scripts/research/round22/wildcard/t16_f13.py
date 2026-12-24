"""What large investors hold (13F, point in time by the day a filing was accepted). Read 50 days after each quarter, when nearly all have filed; bought one full session later."""
from us import *
pos = {str(x).zfill(10): i for i, x in enumerate(ciks)}; o = []
for y in range(2013, 2027):
    p = D / f"f13/features_{y}.parquet"
    if not p.exists(): print("missing", y); continue
    o.append(duckdb.sql(f"""select lpad(cast(issuer_cik as varchar),10,'0') cik, period_of_report::date q, n_managers n, n_new, n_exits, n_increased ni, n_decreased nd, shares_total sh, shares_change_qoq dsh, pct_reported pr, knowledge_date k
      from (select *, row_number() over (partition by ticker, period_of_report order by knowledge_date desc) rn from '{p}' where knowledge_date::date <= period_of_report::date + 50 and knowledge_date::date > period_of_report::date) where rn=1""").df())
o = pd.concat(o); o["j"] = o.cik.map(pos); o = o.dropna(subset=["j"]).sort_values("n").drop_duplicates(["j", "q"], keep="last"); o["j"] = o.j.astype(int); o["q"] = pd.to_datetime(o.q); o.to_parquet(D / "f13_q.parquet")
print("quarters", o.q.nunique(), o.q.min().date(), o.q.max().date(), "names a quarter", o.groupby(o.q.dt.year).size().div(o.groupby(o.q.dt.year).q.nunique()).round().astype(int).to_dict(), "median share filed", o.pr.median())
G = {int(np.searchsorted(days, np.datetime64((q + pd.Timedelta(days=51)).date()))): x.set_index("j") for q, x in o.groupby("q")}; ts = [t for t in sorted(G) if t < T - 5]
def sig(k):
    def get(t):
        x = G[t]; s = np.full(N, np.nan)
        with np.errstate(all="ignore"):
            so = (np.array(MC[t - 1]) / np.array(P[t - 1]))[x.index.values]
            v = {"net new holders": (x.n_new - x.n_exits) / x.n, "net adders": (x.ni - x.nd) / x.n, "share of company bought": x.dsh / so, "share of company held": x.sh / so, "holders": x.n}[k]
        s[x.index.values] = np.where(x.n.values >= 5, v, np.nan); return s
    return get
for nm, u in {"2bn+": dict(mc=(2e9, 1e13), dv=1e7), "300m-2bn": dict(mc=(3e8, 2e9)), "50-300m": dict(mc=(5e7, 3e8), dv=3e5, px=2)}.items():
    for k in ("net new holders", "net adders", "share of company bought", "share of company held", "holders"):
        for h in (21, 62): show(f"13F {k} {nm} h{h}", xsec(sig(k), ts, h, 10, **u), h, 62)
