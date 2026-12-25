"""Candidates of Report Day on the repaired table -> data/cand.parquet, and the list to fetch from LSE (z over .95, or s or g over .98; $500m+; half-spread under 0.5%; fresh; first session after acceptance)."""
import sys, numpy as np, pandas as pd; from pathlib import Path
H = Path(__file__).resolve().parent; sys.dont_write_bytecode = True; sys.path.insert(0, str(H.parents[1] / "round22/review_us_books_2")); from base import *
E = pd.read_parquet(H / "data/ev.parquet"); E["age"] = age(E.j.values, np.maximum(E.e0.values, 0)); mn = E.et.dt.hour * 60 + E.et.dt.minute; d = E.et.values.astype("datetime64[D]")
s0 = np.searchsorted(days, d); trad = days[np.minimum(s0, T - 1)] == d
# first session the report can be bought at the opening: accepted by 09:00 of a session = that session, later = the next one
first = np.where(trad & (mn.values < 540), s0, np.where(trad, s0 + 1, s0)); E["mn"] = mn; E["pm"] = trad & (mn.values >= 540) & (mn.values < 955); E["eve"] = trad & (mn.values >= 955) & (mn.values < 1050); E["late"] = trad & (mn.values >= 1050); E["f0"] = first
E["ok"] = (E.mc >= 5e8) & (E.hsc < .005) & (E.px >= 2) & (E.age < 3) & (E.e0 == E.f0) & ~E.pm; E["yr"] = yr[np.minimum(np.maximum(E.e0, 0), T - 1)]; E["sym"] = YS[E.j]; E["day"] = days[np.minimum(E.f0, T - 1)]
E["src_ok"] = np.isfinite(E.eo); E.to_parquet(H / "data/cand.parquet"); b = E[E.ok & (E.yr >= 2014)]
print("reports", len(b), "accepted during the session", int((E.pm & (E.mc >= 5e8)).sum()), "fills later than the first session", int(((E.e0 != E.f0) & (E.mc >= 5e8) & (E.hsc < .005) & (E.yr >= 2014)).sum()))
for k in "zsg": w = b[(b[k] > .95) & (b.yr >= 2016)]; print(k, "over .95:", len(w), "with an opening", int(w.src_ok.sum()), "open to close %.2f, over IWM %.2f" % (100 * w.r1.mean(), 100 * w.x1.mean()), "evening", int(w.eve.sum()), "late", int(w.late.sum()), "| no opening, source/dead", int((~w.src_ok).sum()), int((~w.src_ok & (w.src == 0)).sum()))
print(b[(b.z > .95)].groupby("yr").agg(n=("z", "size"), days=("e0", "nunique"), r=("r1", "mean")).T.round(4).to_string())
f = b[((b.z > .95) | (b.s > .98) | (b.g > .98)) & (b.day >= pd.Timestamp("2017-01-03"))]; lse = set(pd.read_parquet(RS / "round22/ndx_stocks_in_play/data/pairs.parquet", columns=["symbol"]).symbol); f = f.assign(ls=f.sym.astype(str).str.replace("-", ".", regex=False)); print("to fetch", len(f), "at LSE", f.ls.isin(lse).sum(), "after Feb 2026", (f.day >= pd.Timestamp("2026-03-01")).sum())
f = f[f.ls.isin(lse)]; f[["row", "j", "e0", "day", "ls", "et", "mn", "eve", "late", "z", "s", "g", "mc", "hsc"]].to_parquet(H / "data/fetch.parquet")
