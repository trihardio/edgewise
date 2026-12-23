"""Late filers by what the notice says. Return over 63 sessions minus IWM, by phrase, and repeats."""
from base import *
from feefit import charge, first_print
import pickle, glob
from ev2 import line
c = duckdb.connect(); n = c.execute(f"select cik, form, fd, replace(an,'-','') an from '{F}/cat.parquet' where form in ('NT 10-K','NT 10-Q')").df(); n["j"] = n.cik.map(JX); n["k"] = after_date(n.fd); L = sorted({Path(x).name.rsplit("_", 1)[0] for x in glob.glob(str(W / "fts/nt_*.parquet"))})
for p in L: s = set(c.execute(f"select distinct replace(an,'-','') from '{W}/fts/{p}_*.parquet'").df().iloc[:, 0]); n[p] = n.an.isin(s)
n = n.sort_values(["j", "k"]); n["since"] = n.groupby("j").k.diff().fillna(9999); a = n[["j", "k", "form", "since"] + L].drop_duplicates(["j", "k"]); e = features(a); e["age"] = np.minimum(e.k.values - first_print()[e.j.values], 1500); e["fee"] = charge(e, pickle.load(open(W / "fee_model.pkl", "rb"))); e.to_parquet(W / "e_nt.parquet")
e = e[(e.p >= 3) & (e.mc >= 1e8) & ~(e.dv20 < 1e6)]; print(L); print("model fee mean", e.fee.mean().round(3), "median", e.fee.median().round(3))
S = [("all", e), ("first in 200 sessions", e[e.since > 200]), ("again", e[e.since <= 200]), ("fee<5%", e[e.fee < .05]), ("fee<5% 300m", e[(e.fee < .05) & (e.mc > 3e8)]), ("fee>5%", e[e.fee >= .05]), ("10-K", e[e.form == "NT 10-K"]), ("10-Q", e[e.form == "NT 10-Q"])] + [(p, e[e[p]]) for p in L] + [("not " + p, e[~e[p]]) for p in L]
for lab, q in S: print(f"{lab:22s}", line(q, "x", (5, 21, 63, 126)), "med63 %.1f" % (100 * q.x63.median()))
