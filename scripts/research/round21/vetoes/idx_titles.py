"""Which kinds of exchange notice should kill a holding? Every common title class (first four words) and a few hand-made groups, same kill test. Notices from 2023-07."""
import sys, pathlib; sys.dont_write_bytecode = True
import numpy as np, pandas as pd
from idx_kill import *
EV = ME.parents[1]; a = pd.read_parquet; import re
src = open(ME.parents[1] / "round19/review_events/idx.py").read(); evd = re.search(r"^EV\s*=.*$", src, re.M); sys.path.insert(0, str(ME.parents[1] / "round19/review_events")); import idx as ev
a = ev.feed(); a["d0"] = a.t.dt.normalize() + pd.to_timedelta((a.t.dt.hour >= 16).astype(int), "D"); t = a.title.str.lower().str.replace(r"\[.*?\]", " ", regex=True).str.replace(r"[^a-z ]", " ", regex=True).str.split(); a["k"] = t.str[:4].str.join(" "); low = a.title.str.lower(); print("notices", len(a), a.t.min(), a.t.max())
H = {"UMA": r"unusual market activity|\buma\b", "volatility question": r"volatilitas", "suspension": r"suspen|penghentian sementara", "rights issue": r"hmetd|rights issue|hak memesan efek", "private placement": r"tanpa hmetd|tanpa hak memesan", "resignation": r"pengunduran diri|mengundurkan", "lawsuit": r"pkpu|pailit|gugatan|perkara", "late accounts": r"keterlambatan|penundaan|denda|peringatan tertulis", "public expose": r"public expose|paparan publik", "affiliate deal": r"afiliasi|benturan kepentingan", "buyback": r"pembelian kembali|buyback", "auditor": r"akuntan publik", "ownership": r"kepemilikan", "exchange question": r"permintaan penjelasan|penjelasan atas", "bond trouble": r"gagal bayar|penundaan pembayaran", "change of control": r"pengendali|pengambilalihan", "ipo money": r"penggunaan dana", "media denial": r"pemberitaan|media massa"}
S = {n: low.str.contains(p, regex=True) for n, p in H.items()}; n = a.k.value_counts(); S |= {k: a.k == k for k in n[n >= 120].index if k}; rows = []; best = {}
for s, m in S.items():
    G = a[m][["code", "d0"]].drop_duplicates().assign(kind="x", n=20, d1=pd.NaT, w=1.)
    for w in (20, 60):
        k = kills(mask(days, cols, ["x"], G, n=w)); 
        if (k >= 0).sum() < 10: continue
        q = table(k); z = summ(q); g = q.groupby(q.d.dt.year).apply(lambda g: summ(g)[4]); rows.append((s, w, int(m.sum()), z[0], z[4], z[5], z[1], int((g > 0).sum()), len(g))); best[s, w] = k
R = pd.DataFrame(rows, columns="title win notices kills gain t own up yrs".split()); R.to_csv(ME / "data/title_scan.csv", index=False); print(len(R), "cells; t above 2:", int((R.t > 2).sum()), "below -2:", int((R.t < -2).sum()), "median gain", round(R.gain.median(), 1)); print(R[R.kills >= 20].sort_values("t", ascending=False).head(16).round(1).to_string(index=False)); print(R[R.kills >= 20].sort_values("t").head(6).round(1).to_string(index=False))
