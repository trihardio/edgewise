"""Ticker of dead companies from Form 4s (issuer trading symbol), so that the Nasdaq flag covers them: 4 or 5 letters = Nasdaq. -> data/sym.npz"""
import sys; sys.dont_write_bytecode = True
import duckdb, numpy as np, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"; Z = D.parents[2] / "round19/us_factory/data/ZipLime/data/pit"
z = dict(np.load(D / "pan.npz")); c = duckdb.connect(); c.execute("set memory_limit='900MB'; set threads=2")
q = c.execute(f"select lpad(issuer_cik::varchar,10,'0') cik, upper(trim(ticker)) t, count(*) n, max(event_date) d from read_parquet('{Z}/**/*.parquet', union_by_name=true) where ticker is not null and issuer_cik is not null group by 1,2").df()
q = q[q.t.str.fullmatch(r"[A-Z]{1,5}([.\-][A-Z])?").fillna(False)].sort_values(["cik", "n"]).drop_duplicates("cik", keep="last").set_index("cik").t
cik = pd.Series(z["cik"].astype(str)); f4 = cik.map(q).fillna("").values; ys = z["ys"].astype(str); dead = z["last"] < len(z["days"]) - 15; use = np.where(ys != "", ys, f4).astype(str)
nas = np.where(dead, [len(s.split(".")[0].split("-")[0]) >= 4 for s in use], z["nas"]); live = ~dead & (ys != "")
print("dead", dead.sum(), "with symbol now", int((dead & (use != "")).sum()), "nasdaq dead", int((dead & nas).sum()), "nasdaq live", int((~dead & nas).sum()))
print("rule check on living names: 4+ letters says Nasdaq, list says", pd.crosstab([len(s) >= 4 for s in ys[live]], z["nas"][live]).values.tolist())
print("live without Yahoo symbol", int((~dead & (ys == "")).sum()), list(f4[~dead & (ys == "")][:20]))
np.savez(D / "sym.npz", ys=use.astype("U8"), nas=nas.astype(bool), dead=dead)
