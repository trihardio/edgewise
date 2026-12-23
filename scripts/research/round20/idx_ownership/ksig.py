"""Signals from the KSEI holder-type table. Every frame is month-end x stock; at() stamps it on the first session of the next month, so a book fills on the second."""
import numpy as np, pandas as pd, panel
from own import T
G = {"LINST": ["L_IS","L_PF","L_MF"], "LMF": ["L_MF"], "LIS": ["L_IS"], "LPF": ["L_PF"], "LID": ["L_ID"], "LCP": ["L_CP"], "LSC": ["L_SC"], "LFD": ["L_FD"], "LIB": ["L_IB"], "LOT": ["L_OT"],
     "F": [t for t in T if t[0] == "F"], "FMF": ["F_MF"], "FIB": ["F_IB"], "FPF": ["F_PF"], "FCP": ["F_CP"], "FID": ["F_ID"], "FSC": ["F_SC"], "FIS": ["F_IS"], "FOT": ["F_OT"], "FFUND": ["F_MF","F_PF","F_IS","F_FD","F_OT"],
     "INST": ["L_IS","L_PF","L_MF","F_MF","F_PF","F_IS","F_IB","F_OT"], "RET": ["L_ID","F_ID"], "SC": ["L_SC","F_SC"], "CP": ["L_CP","F_CP"]}
def frac():
    x = pd.read_parquet(panel.D / "own.parquet"); x = x[(x.num > 0) & (x.code.str.len() == 4)]; x["me"] = pd.to_datetime(x.file); x = x.drop_duplicates(["me", "code"], keep="last"); tot = x[T].sum(axis=1); W = {}
    for k, c in G.items(): x["v"] = x[c].sum(axis=1) / x.num.clip(lower=tot); W[k] = x.pivot(index="me", columns="code", values="v").astype(float)
    x["v"] = x.num; W["num"] = x.pivot(index="me", columns="code", values="v"); h = sum((x[t] / tot) ** 2 for t in T); x["v"] = h; W["hhi"] = x.pivot(index="me", columns="code", values="v"); x["v"] = tot / x.num; W["dep"] = x.pivot(index="me", columns="code", values="v")
    full = pd.date_range(W["num"].index[0], W["num"].index[-1], freq="BME"); W = {k: w.groupby(w.index.to_period("M")).last().reindex(full.to_period("M")) for k, w in W.items()}; return W
def at(w, days, delay=0):
    """month-end frame -> stamped on session 1 (+delay) of the following month"""
    i = [days.searchsorted((p + 1).start_time) + delay for p in w.index]; ok = [k < len(days) for k in i]; o = w[ok].copy(); o.index = days[[k for k in i if k < len(days)]]; return o[~o.index.duplicated(keep="last")]
