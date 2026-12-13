"""Concentration diagnostics for one version on one split: without best 3 coins / best 10 days, by year, by month,
top coins and days. Usage: diag.py <trades.parquet> <ver> <split>"""
import sys

import pandas as pd

import common as C

df = pd.read_parquet(C.OUT / sys.argv[1])
df = df[(df.ver == sys.argv[2]) & (df.split == sys.argv[3])]
day = df.time.dt.floor("D")
bc = df.groupby("sym").R1.sum().sort_values(ascending=False)
bd = df.groupby(day).R1.sum().sort_values(ascending=False)
print("n", len(df), "filled", int(df.filled.sum()), "coins", df.sym.nunique(), "days", day.nunique(), "meanR", round(df.R1.mean(), 4))
print("without best 3 coins", round(df[~df.sym.isin(bc.index[:3])].R1.mean(), 4), list(bc.index[:3]), bc.iloc[:3].round(2).tolist())
print("without best 10 days", round(df[~day.isin(bd.index[:10])].R1.mean(), 4))
print("best 10 days share of total R", round(bd.iloc[:10].sum() / df.R1.sum(), 3))
print("by year:", df.groupby(df.time.dt.year).agg(n=("R1", "size"), meanR=("R1", "mean"), meanR2=("R2", "mean")).round(3).to_dict("index"))
print("by month:", df.groupby(df.time.dt.strftime("%Y-%m")).R1.agg(["size", "sum"]).round(2).to_dict("index"))
print("top days:", bd.iloc[:10].round(2).to_dict())
