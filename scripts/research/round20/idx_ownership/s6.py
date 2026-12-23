"""Filing dates alone (no PDF needed): do ownership filings, buyback notices and concentration notices say anything about the next 1-3 months?"""
import glob, re, sys, numpy as np, pandas as pd, panel
sys.path.insert(0, str(panel.R19)); import ix, lib
m = panel.load(); m["mkt"] = m["mkt"]
x = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(panel.R19 / "data/idx_ann/*.parquet")))]).drop_duplicates("Id2"); x["t"] = pd.to_datetime(x.TglPengumuman); x["T"] = x.JudulPengumuman.str.lower().str.replace(r"\s+", " ", regex=True); x["code"] = x.code.str.strip().str[:4]
code_in = x.JudulPengumuman.str.extract(r"\(([A-Z]{4})\)")[0]; 
E = {"own filing": x["T"].str.contains("setiap perubahan kepemilikan|laporan kepemilikan saham"), "buyback plan": x["T"].str.contains(r"rencana.*(?:pembelian kembali|buyback).*saham|(?:pembelian kembali|buyback).*saham.*rencana|informasi pembelian kembali \(buyback\)"), "buyback result": x["T"].str.contains(r"(?:hasil|realisasi|pelaksanaan).*(?:pembelian kembali|buyback)"), "treasury sale": x["T"].str.contains("pengalihan saham.*(?:kembali|treasur|buyback)"), "concentration": x["T"].str.contains("terkonsentrasi tinggi")}
for k, q in E.items():
    e = x[q][["t", "code"]].copy()
    if k == "concentration": e["code"] = code_in[q]; e = e[e.code.notna()]
    e = e.sort_values("t"); d = e.groupby("code").t.diff(); first = e[d.isna() | (d > pd.Timedelta(days=30))]
    s = ix.study(m, first, ks=(1, 5, 20, 60), minval=1e9); ix.show(k + " first", s, ks=(1, 5, 20, 60)); lib.log("event", k, "first in 30 days, buy next open, 1/5/20/60 sessions", "see s6")
    if k == "own filing":
        c = e.assign(one=1).set_index("t").groupby("code").one.rolling("20D").sum().reset_index(); 
        for a, b in ((3, 5), (5, 10), (10, 999)):
            z = c[(c.one >= a) & (c.one < b)].sort_values("t"); d = z.groupby("code").t.diff(); z = z[d.isna() | (d > pd.Timedelta(days=30))]; ix.show(f"  cluster {a}-{b} in 20d", ix.study(m, z, ks=(1, 5, 20, 60), minval=1e9), ks=(1, 5, 20, 60)); lib.log("event", f"own filing cluster {a}-{b}", "", "see s6")
