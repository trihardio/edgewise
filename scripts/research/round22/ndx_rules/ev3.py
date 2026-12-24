"""Leavers' rebound and joiners' first year, event by event (excess over QQQ, from look3.py's table)"""
import pandas as pd, numpy as np
v = pd.read_parquet("data/ev_win.parquet"); v["y"] = v.eff.str[:4].astype(int)
x = v[(v.kind == "swap") & (v.side == "rem")].sort_values("eff")
print("swap leavers, excess after 20/125/250:", " ".join(f"{r[0][2:7]}{r[1]}:{100*r[2]:+.0f}/{100*r[3]:+.0f}/{100*r[4]:+.0f}" for r in x[["eff", "t", "eff 20", "eff 125", "eff 250"]].values))
for a, b in ((2010, 2018), (2019, 2026)):
    for k in ("eff 20", "eff 125", "eff 250"):
        q = x[x.y.between(a, b) & (x.y != 2020)].groupby("eff")[k].mean().dropna(); print(a, b, "without 2020", k, f"{100*q.mean():+.1f}% t{q.mean()/q.std()*len(q)**.5:.1f} n{len(q)}")
j = v[(v.side == "add") & ~v.spin & v.kind.isin(["annual", "swap"])]
for k in ("annual", "swap"): print("joiners", k, "one year after, by year of entry:", " ".join(f"{y}:{100*g['eff 250'].mean():+.0f}({g['eff 250'].notna().sum()})" for y, g in j[j.kind == k].groupby("y")))
l = v[(v.side == "rem") & (v.kind == "annual")]
print("annual leavers open 1 to eve by year", " ".join(f"{y}:{100*g['open 1 to eve'].mean():+.1f}" for y, g in l.groupby("y")))
print("annual joiners eve day by year", " ".join(f"{y}:{100*g['last day (eve)'].mean():+.1f}" for y, g in j[j.kind == "annual"].groupby("y")), "| next 5", " ".join(f"{y}:{100*g['eff 5'].mean():+.1f}" for y, g in j[j.kind == "annual"].groupby("y")))
