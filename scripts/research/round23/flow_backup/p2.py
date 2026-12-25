"""The plan with this lab's changes: Flow Book on cleaned taker buying, Lean on Bybit's crowd, Gate over 1 to 200."""
from p0 import *
rd = lambda f: pd.read_parquet(D / f)["ret"]; X = pd.read_parquet(D / "f1.parquet"); q = pd.read_parquet(D / "g1.parquet")
fc = R["flowc"].dropna(), R2["flowc"].dropna(); z = lambda k: tuple((a + (X[k + s] - X["as it is" + s]).reindex(a.index).fillna(0)) for a, s in zip(fc, ("", "|2x")))
nl = pd.read_csv(ME / "returns_lean_two_bybit_crowd.csv", index_col=0, parse_dates=True)["ret"]; new = {"flow_sw": (*z("same window"), .75, .27, 1.5), "flow_m328": (*z("moves 3-28"), .75, .27, 1.5), "leanY": (nl, rd("leanY_roll_2x.parquet"), .5, .28, .9), "leanO": (rd("leanY_old.parquet"), rd("leanY_old_2x.parquet"), .5, .28, .9), "gate200": (q["half 1-100, half 101-200"], q["half 1-100, half 101-200|2x"], .4, .28, .65), "gate101": (q["ranks 101-200"], q["ranks 101-200|2x"], .4, .28, .65)}
for k, (a, b, h, c, g) in new.items(): add(k, a, b, h=h, crash=c, g=g)
M.ALL["flow_sw"] = M.ALL["flow_m328"] = (None, "cr", 1.5, .75, None, 0, None, "USD", "later"); M.PROXY.update(flow_sw="flow1", flow_m328="flow1", leanY="lean_hist", leanO="lean_hist")
sw = lambda **m: [m.get(n, n) for n in M.N6]
menus = {"flow same window": sw(flowc="flow_sw"), "flow moves 3-28": sw(flowc="flow_m328"), "lean old, my rebuild": sw(lean_two="leanO"), "lean Bybit crowd": sw(lean_two="leanY"), "both changes": sw(flowc="flow_sw", lean_two="leanY"), "both + gate 1-200": sw(flowc="flow_sw", lean_two="leanY") + ["gate200"], "+ gate 101-200": M.N6 + ["gate101"], "+ gate 1-200": M.N6 + ["gate200"], "gate 1-200 for lean": sw(lean_two="gate200")}
qq, T, D_ = judge(menus); print(T.loc[["flowc", "flow_sw", "flow_m328", "lean_two", "leanO", "leanY", "gate200", "gate101"], ["years", "mean", "vol", "a", "b", "c", "plan"]].round(3).to_string()); judge({k: menus[k] for k in ("lean Bybit crowd", "both changes", "+ gate 1-200")}, zero=("flowc", "flow_sw"), fcs=(2.,), D=D_)
log([["plan", f"{r['name']}|{r.fc}", r.plan, "", r.bad, r.added] for _, r in qq.iterrows()])
