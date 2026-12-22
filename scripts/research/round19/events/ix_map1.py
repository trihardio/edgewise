import pandas as pd, numpy as np, ix
m = ix.load(); m["C"].to_pickle("/dev/null"); C = m["C"]; print(C.shape, "median daily mkt", m["mkt"].mean(), ((1+m["mkt"]).groupby(C.index.year).prod()-1).round(2).to_dict())
L = ix.H / "data/idx_lists"; u = pd.read_parquet(L / "uma.parquet"); s = pd.read_parquet(L / "susp.parquet")
u = pd.DataFrame(dict(code=u.CompanyID.str.strip(), t=pd.to_datetime(u.UMADate) + pd.Timedelta(hours=18)))
s = pd.DataFrame(dict(code=s.Kode.str.strip().str[:4], t=pd.to_datetime(s.Date).dt.normalize() + pd.Timedelta(hours=18), typ=s.Info_Type))
for mv in (1e8, 1e9, 1e10): ix.show(f"UMA all val>{mv:.0e}", ix.study(m, u, minval=mv))
x = ix.study(m, u)
for n, q in (("UMA pre20>50%", x[x.pre20 > .5]), ("UMA pre20 0..50%", x[(x.pre20 > 0) & (x.pre20 <= .5)]), ("UMA falling", x[x.pre20 < 0])): ix.show(n, q)
for y in (2024, 2025, 2026): ix.show(f"UMA {y}", x[x.t.dt.year == y])
for typ in ("SPT", "UPT"):
    x = ix.study(m, s[s.typ == typ], minval=1e8); ix.show("susp " + typ, x); ix.show("  >1bn", x[x.val > 1e9]) if len(x) else 0
    for y in (2024, 2025, 2026): ix.show(f"  {y}", x[x.t.dt.year == y])
    ix.show("  pre20>50%", x[x.pre20 > .5]); ix.show("  pre20>150%", x[x.pre20 > 1.5]); ix.show("  pre20<0", x[x.pre20 < 0])
