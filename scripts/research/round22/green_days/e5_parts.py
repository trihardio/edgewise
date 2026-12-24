"""What carry, hedged, netted and each market's books do to the green share: every pool tried in 12 ways (3 weightings, 2 menu sizes, 2 margins), averages shown. 2x costs.
Then: does a book that paid on the red days of the others go on doing so, and does hiring such books make the account greener?"""
from lib import *
HOW, TOPS, GR = ("erc", "equal", "minvar"), (24, 45), (2., 3.); PARTS = {"flow1", "flow2", "flowv", "listing1", "listing2", "unlock", "picker"}
TREND = [n for n in REAL if n not in HEDGED]
P = {"all books": REAL, "no carry": [n for n in REAL if n not in CARRY], "no hedged": TREND, "hedged only": [n for n in REAL if n in HEDGED], "hedged no carry": [n for n in REAL if n in HEDGED - CARRY], "no netted account": [n for n in REAL if n != "shared"], "netted for its parts": [n for n in REAL if n not in PARTS],
     "parts not netted": [n for n in REAL if n in HEDGED and n != "shared"], "no Filing hedged": [n for n in REAL if n != "fasth"], "no IDX": [n for n in REAL if PL[n] != "id"], "no US": [n for n in REAL if PL[n] != "us"], "no crypto": [n for n in REAL if PL[n] != "cr"], "with option sellers": REAL + sorted(SOLD), "with crash ladders": REAL + sorted(LADDER)}
X, rows = {}, []
for nm, p in P.items():
    g = [];
    for how in HOW:
        for t in TOPS:
            for gr in GR: x, W = go(p, how, gr, top=t); X[nm, how, t, gr] = x[:"2026-11-30"]; g.append(green(x) | dict(n=np.mean([len(w) for w in W.values()])))
    g = pd.DataFrame(g); rows.append(dict(pool=nm) | g[["n", "yr", "sr", "dd", "day", "wkday", "wkend", "week", "month", "wd", "wm", "rd", "rw", "rm"]].mean().to_dict())
t = pd.DataFrame(rows).set_index("pool")
# difference in Sharpe against "all books", same config, same swings, t from months
for nm in P:
    d = [];
    for k in [k for k in X if k[0] == nm]: a, b = X[k], X[("all books",) + k[1:]]; d.append(a / a.std() - b / b.std())
    m = pd.concat(d, axis=1).mean(axis=1).resample("ME").sum(); t.loc[nm, "t_vs_all"] = m.mean() / m.std() * len(m) ** .5 if m.std() > 0 else 0
t.to_csv(H / "data/e5.csv", float_format="%.3f"); print(t.round(1).to_string())
# persistence of paying on red days, year by year; z: each book at 10% swings a year from its own past
r = R2[REAL][:"2026-11-30"]; rk = []; W = {}
def paid(h, on=None):
    z = h / (h.std() * 365 ** .5) * .1; C = h.resample("W").sum(min_count=1).corr(min_periods=26); o = {}
    for b in z:
        k = [n for n in z if n != b and not C.loc[b, n] > .5 and z[n].notna().sum() > 200]; mix = z[k].mean(axis=1); q = pd.concat([z[b], mix], axis=1, keys=["b", "m"]).dropna()
        if len(q) > 200: o[b] = (1e4 * q.b[q.m < 0].mean(), 1e4 * q.b.mean())
    return pd.DataFrame(o, index=["red", "all"]).T
for y in range(2022, 2027):
    h = r[f"{y-3}-01-01":f"{y-1}-12-31"]; a = paid(h.loc[:, h.notna().sum() >= 364]); b = paid(r.loc[str(y)].dropna(axis=1, how="all")); j = a.join(b, lsuffix="0", rsuffix="1", how="inner"); top = j.red0 >= j.red0.median(); x0, x1 = j.red0 - j.all0, j.red1 - j.all1
    rk.append(dict(year=y, books=len(j), rank_corr_red=j.red0.corr(j.red1, "spearman"), rank_corr_mean=j.all0.corr(j.all1, "spearman"), rank_corr_shelter=x0.corr(x1, "spearman"), top_half_next=j.red1[top].mean(), low_half_next=j.red1[~top].mean()))
    ns = [n for n in j.red0.sort_values(ascending=False).index if n in REAL and j.red0[n] > 0][:16]; ex = a["all"][ns] * 0 + .05; W[y] = weights(R2, y, ns, ex, "erc")
print(pd.DataFrame(rk).round(2).to_string(index=False)); g = green(chain(R2, W)); print("hire the 16 best payers on past red days:", {k: round(float(v), 1) for k, v in g.items()})
g = green(go(REAL, "erc", top=16)[0]); print("hire the 16 best by past Sharpe:        ", {k: round(float(v), 1) for k, v in g.items()})
