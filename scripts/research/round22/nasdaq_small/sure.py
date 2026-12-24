"""How sure is the do-not-hold list? Share of flagged companies that fell, and that lost to IWM, by number of reasons at the moment of the flag; cap $40m to $1bn, $1+, from the next open; a company counts once in 126 sessions"""
from ph import *
import misc_rs
fl = pd.read_parquet(W / "flags.parquet"); A = []; rj, rk = misc_rs.splits(); A.append(pd.DataFrame({"j": rj, "k": rk + 1, "t": "rs"}))
for nm, t in (("nt", ["fNT 10-Q", "fNT 10-K"]), ("s1", ["fS-1"]), ("302", ["i3.02"]), ("d", ["fD"]), ("14c", ["fPRE 14C", "fDEF 14C"]), ("301", ["i3.01"]), ("eq", ["p_cequity"])): A.append(fl[fl.t.isin(t)][["j", "k"]].assign(t=nm))
for nm, n in (("rd", "regdirect"), ("bid", "bidlow"), ("reg", "regained")): A.append(hits(n)[["j", "k"]].assign(t=nm))
a = pd.concat(A).drop_duplicates(); a = a[(a.k > 700) & (a.k < T)].sort_values(["j", "k"]).reset_index(drop=True); K = a.k.values; key = a.j.values.astype("i8") * 10000 + K; n = np.zeros(len(a), int)
for t, w in [(t, 250 if t == "rs" else 126) for t in a.t.unique()]: ky = np.sort(key[a.t.values == t]); n += (np.searchsorted(ky, key, side="right") > np.searchsorted(ky, np.maximum(key - w, a.j.values.astype("i8") * 10000)))
a["n"] = n; a["rs"] = 0; ky = np.sort(key[a.t.values == "rs"]); a["rs"] = np.searchsorted(ky, key, side="right") > np.searchsorted(ky, np.maximum(key - 250, a.j.values.astype("i8") * 10000)); a = a.sort_values(["j", "k", "n"]).drop_duplicates(["j", "k"], keep="last"); m = np.array([MC[k - 1, j] for j, k in zip(a.j, a.k)]); a = a[(m >= 4e7) & (m < 1e9)]
for nm, u in [(f"{x} reasons or more", a.n >= x) for x in (1, 2, 3, 4, 5)] + [("reverse split and 2 more", a.rs & (a.n >= 3)), ("reverse split and 3 more", a.rs & (a.n >= 4))]:
    q = fresh(a[u][["j", "k"]], 126); e = features(q, (63, 126)); e = e[e.p >= 1]; e = e.merge(features(q, (250,))[["j", "k", "s250", "ent"]].rename(columns={"ent": "e2"}), on=["j", "k"], how="left"); o = []
    for h in (63, 126, 250): ok = e.ent + h <= T; v = np.expm1(e[f"s{h}"][ok]); x = np.minimum(e.ent[ok] + h, T); rel_ = v - np.expm1(CI[x] - CI[e.ent[ok]]); yy = (rel_ > 0).groupby(yr[e.k[ok]]).mean(); o.append(f"{h}: fell {100*(v<0).mean():.0f}% lost to IWM {100*(rel_<0).mean():.0f}% (worst year {100*(1-yy.max()):.0f}%) median {100*v.median():.0f}%")
    print(f"{nm:26s} n{len(e):5d} companies {e.j.nunique():4d} |", " | ".join(o), flush=True)
