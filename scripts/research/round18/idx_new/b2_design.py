"""N3 + N1b, design to 2024-12: market gates checked at each monthly rebalance, then the book size and keep rule. Fixed list of ten versions."""
from book import *
m = load(); f = facts(m); idx = m["TR"].index
net = ((m["fbuy"] - m["fsell"]) * m["R"]).sum(axis=1); val = m["value"].sum(axis=1); fl = net.rolling(20).sum() / val.rolling(20).sum()
G = {"none": None, "flow>med": fl > fl.rolling(250, min_periods=120).median(), "flow>0": fl > 0, "bull": m["bull"].astype(bool)}
S = {"SUE+EP+ROE": score(m, f, ["sue", "ep", "roe"], "all"), "SUE+EP+HI": score(m, f, ["sue", "ep", "dist52"], "all")}
rows, cur = [], {}
def add(nm, s, **k):
    e, t = run(m, s, **k); e2, _ = run(m, s, mult=2.0, **k); r = e.pct_change().dropna(); o = odd(r.index); sh = lambda x: x.mean() / x.std() * 245 ** .5; b = m["bull"].reindex(r.index)
    y = (1 + r).groupby(r.index.year).prod().sub(1).mul(100); a2 = stats(e2)
    rows.append(dict(ver=nm) | stats(e, t) | dict(cagr2=a2["cagr"], sh2=a2["sharpe"], sh_odd=sh(r[o]), sh_even=sh(r[~o]), not_bull=24500 * r[~b].mean()) | {str(k): v for k, v in y.items()}); cur[nm] = e
for sn, s in S.items():
    for gn, g in G.items(): add(f"{sn}|{gn}", s, gate=g)
    for N, kp in ((10, 2.0), (20, 2.0), (15, 1.5), (15, 3.0)): add(f"{sn}|N{N} keep{kp}", s, N=N, keep=kp)
T = pd.DataFrame(rows).round(2); T.to_csv("out/b2_design.csv", index=False); pd.DataFrame(cur).to_parquet("cache/b2_curves.parquet")
print(T[["ver", "cagr", "sharpe", "dd", "cagr2", "sh2", "sh_odd", "sh_even", "not_bull", "2021", "2022", "2023", "2024", "n_yr", "mean_tr", "win"]].to_string(index=False))
# composite map: the frozen score against the map bar (2.8% excess over 60 sessions in both halves)
fw = 100 * (m["TR"].shift(-61) / m["TR"].shift(-1) - 1)
for sn, s in S.items():
    y = fw.where(m["all"] & s.notna()).iloc[60::5]; y = y[y.notna().sum(axis=1) >= 45]; ex = y.sub(y.mean(axis=1), axis=0); p = s.reindex(y.index).where(y.notna()).rank(axis=1, ascending=False) <= 15
    e = ex.where(p).mean(axis=1); o = odd(e.index); ic = s.reindex(y.index).rank(axis=1).corrwith(y.rank(axis=1), axis=1)
    print(sn, "top 15 excess over 60 sessions: odd %.2f even %.2f t %.1f IC %.2f" % (e[o].mean(), e[~o].mean(), tq(e), ic.mean()), e.groupby(e.index.year).mean().round(1).to_dict())
