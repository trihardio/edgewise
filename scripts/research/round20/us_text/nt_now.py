"""What borrowing the recent late filers costs today (IBKR's public list)."""
from base import *
b = pd.read_csv(W / "borrow/usa_2026-12-23.txt", sep="|", skiprows=1, dtype=str); b.columns = [c.strip("#") for c in b.columns]; b = b[b.CUR == "USD"]; b["fee"] = pd.to_numeric(b.FEERATE, errors="coerce"); b["av"] = pd.to_numeric(b.AVAILABLE.str.replace(">", ""), errors="coerce"); b["sym"] = b.SYM.str.replace(" ", "-"); fx = b.dropna(subset=["fee"]).drop_duplicates("sym").set_index("sym")
f = duckdb.sql(f"select cik, form, max(fd) fd from '{F}/cat.parquet' where form in ('NT 10-K','NT 10-Q') and fd>='2026-03-01' group by 1,2").df(); f["j"] = f.cik.map(JX); f["age"] = T - 1 - after_date(f.fd)
e = features(pd.DataFrame({"j": f.j, "k": T - 1, "form": f.form, "age": f.age}), hs=(1,)); e["sym"] = YS[e.j]; e["fee"] = e.sym.map(fx.fee); e["av"] = e.sym.map(fx.av); q = e[(e.p >= 3) & (e.mc >= 1e8)]
print(len(e), len(q)); print(q.sort_values("mc")[["sym", "form", "age", "mc", "p", "dv20", "m126", "fee", "av"]].assign(mc=lambda x: (x.mc / 1e6).round(), dv20=lambda x: (x.dv20 / 1e6).round(1)).round(2).to_string(index=False)[:3300]); print(q.fee.describe(), (q.fee.isna()).sum())
