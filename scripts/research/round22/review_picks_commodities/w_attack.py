import sys, numpy as np, pandas as pd
from pathlib import Path
from sim import *; from w_mix import *; from w_full import FUND, FEE
H = Path(__file__).resolve().parent; D = pd.read_pickle(H / "data/w_mix_base.pkl"); r, V, Y2, X, B, y = (D[k] for k in ("r", "V", "Y2", "X", "B", "y")); cost, roll = era(r.index); S0 = "1995-01-05"
def line(t, z): s, yy = stats(z); print(f"{t:34s}", {k: float(v) for k, v in s.items()}, era_line(z), flush=True)
def comb(names): on = sum((B[a].abs().sum(axis=1) > 0).astype(float) for a in names).replace(0, np.nan); return scale(sum(B[a] for a in names).div(on, axis=0).fillna(0), r)
line("mix", y); line("mix from 2010", y["2010":]); fam = list(B)
for a in fam: line(f"without {a}", run(comb([b for b in fam if b != a]), r, cost, roll)[0][S0:])
line("own trend only", run(comb(["own trend"]), r, cost, roll)[0][S0:]); line("only the three families that pay", run(comb(["own trend", "ranked trend", "goods"]), r, cost, roll)[0][S0:])
h = r.notna().rolling(60).sum() > 40; line("hold everything, equal risk, 1x", run(scale(weights(h.where(h).astype(float), r), r), r, cost, roll)[0][S0:])
P = run(X, r, cost, roll)[2]; R = r.fillna(0); G = P.shift() * R
line("buys", (P.clip(lower=0).shift() * R).sum(axis=1)[S0:]); line("sells", (P.clip(upper=0).shift() * R).sum(axis=1)[S0:]); g = G[S0:].sum().sort_values(); print("gain by market %", (100 * g).round(0).to_dict()); top = list(g.index[-3:])
q = r.drop(columns=top); W3 = X.drop(columns=top); line("without best three " + ",".join(top), run(W3, q, cost[q.columns], roll[q.columns])[0][S0:])
w = run(X, r, cost, roll)[0]; 
# picks: five strongest a side at each month end, entered at the close after, 60 trading days
sc = X * vol(r); C = R.add(1).cumprod(); fw = lambda n: C.shift(-n - 1) / C.shift(-1) - 1
me = pd.Series(r.index, r.index).groupby([r.index.year, r.index.month]).last(); me = me[(me >= S0)]
for n in (5, 20, 60):
    f = fw(n); a = []
    for d in me:
        s = sc.loc[d]; s = s[s != 0].dropna(); ff = f.loc[d]
        a += [(d, 1, ff[c]) for c in s[s > 0].nlargest(5).index] + [(d, -1, -ff[c]) for c in s[s < 0].nsmallest(5).index]
    a = pd.DataFrame(a, columns=["d", "side", "x"]).dropna(); print(f"picks after {n} days: right {100 * (a.x > 0).mean():.0f}% average {100 * a.x.mean():.2f}% win {100 * a.x[a.x > 0].mean():.1f} loss {100 * a.x[a.x <= 0].mean():.1f} | buys {100 * (a[a.side > 0].x > 0).mean():.0f}% {100 * a[a.side > 0].x.mean():.2f} sells {100 * (a[a.side < 0].x > 0).mean():.0f}% {100 * a[a.side < 0].x.mean():.2f} n {len(a)}")
# only funds a small account can hold: real fund closes the whole way, 5 bp a side, borrow on sells
f = pd.read_parquet(LAB / "data/funds.parquet"); cl = f[[c for c in f if c.endswith("|Close")]].rename(columns=lambda c: c.split("|")[0]); cl = cl[(cl.index >= "2011-06-01") & (cl.index.day_of_week < 5)]; ix = cl.index[cl.GLD.notna()]; bill = cl.BIL.reindex(ix).ffill().pct_change()
fr = pd.DataFrame({c: cl[t].reindex(ix).ffill().pct_change(fill_method=None) - bill for c, t in FUND.items()}); bad = (fr.abs() > .4); print("fund jumps over 40%", {c: [str(d)[:10] for d in fr.index[bad[c]]][:4] for c in fr if bad[c].any()}); fr = fr.mask(bad)
Xf = X[list(FUND)].reindex(ix).ffill(); Xf = scale(Xf.where(fr.notna(), 0), fr); c5 = pd.DataFrame(5e-4, ix, fr.columns); nr = c5 * 0; z, _, Pf = run(Xf, fr, c5, nr); z = z["2012":]; line("17 funds, 5 bp, no borrow", z); sh = Pf.clip(upper=0).abs().sum(axis=1).shift().fillna(0)
for b in (1, 3): line(f"  borrow {b}% a year on sells", z - sh["2012":] * b / 25200)
line("  10 bp a side, borrow 1%", run(Xf, fr, c5 * 2, nr)[0]["2012":] - sh["2012":] / 25200); xl = scale(X[list(FUND)].reindex(ix).ffill().clip(lower=0).where(fr.notna(), 0), fr); line("  buys only, 5 bp", run(xl, fr, c5, nr)[0]["2012":]); line("  futures, same days", y["2012":]); print("average sell weight", round(float(sh["2012":].mean()), 2))
