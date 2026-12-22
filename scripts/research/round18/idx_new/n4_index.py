"""N4: LQ45 / IDX30 / IDX80 changes from the exchange's own evaluation files, 2020-2024. Buy the close of the session after the announcement."""
import json, re
from xlib import *
from xlib import tick
m = load(); TR, idx = m["TR"], m["TR"].index; L = json.load(open("cache/index_lists.json")); lists = {}
for r in L:
    best = {}
    for n, x in r["files"].items():
        if not x: continue
        head = n.upper() + " " + " ".join(" ".join(c for c in q) for s in x.values() for q in s[:5]).upper()
        if r["type"] not in head and len(r["files"]) > 2: continue
        for s in x.values():
            got = {}
            for q in s:
                c = [z.strip() for z in q]
                k = next((i for i, z in enumerate(c[:3]) if re.fullmatch(r"[A-Z]{4}", z)), None)
                if k: got[c[k]] = c
            if abs(len(got) - int(r["type"][-2:])) <= 4 and abs(len(got) - int(r["type"][-2:])) < abs(len(best) - int(r["type"][-2:])): best = got
    if best: lists.setdefault(r["type"], []).append((pd.Timestamp(r["announce"]), set(best)))
ev = []
for t, v in lists.items():
    v.sort(key=lambda z: z[0]); print(t, len(v), [len(s) for _, s in v])
    for (d0, a), (d1, b) in zip(v, v[1:]):
        if (d1 - d0).days > 140 or d1 < idx[0]: continue
        eff = (d1 + pd.offsets.MonthBegin(1)) if d1.day > 3 else d1 + pd.Timedelta(days=5)
        ev += [(t, d1, eff, c, "add") for c in b - a] + [(t, d1, eff, c, "drop") for c in a - b]
E = pd.DataFrame(ev, columns="index ann eff code side".split()).sort_values("ann"); E = E[E.code.isin(TR.columns)]; E.to_csv("out/n4_events.csv", index=False)
u = m["all"]; out = []
for (d, eff, c, side), g in E.groupby(["ann", "eff", "code", "side"]):
    i = idx.searchsorted(d, "right"); j = idx.searchsorted(eff) - 1                       # i: first session after the announcement; j: last session before it takes effect
    r = lambda a, b: 100 * (TR[c].iloc[b] / TR[c].iloc[a] - 1) if 0 <= a < b < len(idx) else np.nan
    ub = lambda a, b: 100 * np.nanmean((TR.iloc[b] / TR.iloc[a] - 1).where(u.iloc[a])) if 0 <= a < b < len(idx) else np.nan
    row = dict(ann=d, code=c, side=side, idx="+".join(sorted(set(g["index"]))), hold=j - i)
    for k, (a, b) in dict(pre5=(i - 6, i - 1), to_eff=(i, j), post5=(j, j + 5), post20=(j, j + 20), post60=(j, j + 60)).items(): row[k] = r(a, b); row[k + "_x"] = r(a, b) - ub(a, b)
    out.append(row)
O = pd.DataFrame(out); O.to_csv("out/n4_index.csv", index=False); o = odd(O.ann); print(len(O), O.side.value_counts().to_dict(), "median hold", O.hold.median())
# odd/even quarters would split announcement months 1,7 from 4,10; use odd and even years instead
o = (O.ann.dt.year % 2 == 1)
for side in ("add", "drop"):
    for nm, s in (("any", O.side == side), ("LQ45", (O.side == side) & O.idx.str.contains("LQ45")), ("IDX80 only", (O.side == side) & (O.idx == "IDX80"))):
        for k in ("pre5", "to_eff", "post5", "post20", "post60"):
            z = O[s][k + "_x"].dropna(); 
            if k != "pre5": print(f"{side:5s}{nm:11s}{k:7s} n {len(z):3d} abs {O[s][k].mean():+.2f} excess {z.mean():+.2f} t {z.mean()/z.std()*len(z)**.5:+.1f} med {z.median():+.2f} oddyr {O[s & o][k+'_x'].mean():+.2f} evenyr {O[s & ~o][k+'_x'].mean():+.2f}")
