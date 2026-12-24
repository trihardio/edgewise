from line import *
v = events(); v = v[(v.side == "add") & (v.a > 25) & (v.eff >= "2012-06-01") & ~v.spin]
for r in v.itertuples():
    s = r.a - 1; i, m = line(s, 60); j = nj[r.n] if r.n >= 0 else np.nan
    if j == j and j in i: continue
    q = ps(s); k = p.col(r.t, days[s], 400) if j != j else int(j); 
    if k < 0: print(r.eff, r.t, "no column", r.n, end=" | "); continue
    print(r.eff, r.t, "k", k, YS[k], last[k], "value %.1f" % (value(s)[k] / 1e9), "turn %.2f" % (float(p.DV20[q, k]) * 252 / value(s)[k]), "NAS", int(NAS[k]), "FIN", int(FIN[k]), sic[k], "age", q - first[k], "from", FROM[k] <= q, "in", bool(M[s, r.n]) if r.n >= 0 else None, "ndxj", j, end=" | ")
