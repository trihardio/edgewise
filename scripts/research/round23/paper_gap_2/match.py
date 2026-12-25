"""Which returns file of rounds 19 to 22 gives each account's own TESTED figures (return, Sharpe, worst fall)?"""
import env, json, re, sys
import numpy as np, pandas as pd
RS = env.HERE.parents[1]
T = pd.read_json(env.HERE / "data" / "tested.json")
def stat(r, n):
    e = (1 + r).cumprod()
    if len(r) < 60 or e.iloc[-1] <= 0: return None
    y = (r.index[-1] - r.index[0]).days / 365.25
    return 100 * (e.iloc[-1] ** (1 / y) - 1), r.mean() / r.std() * np.sqrt(len(r) / y), 100 * (1 - e / e.cummax()).max()
S = []
for rd in ("round19", "round20", "round21", "round22"):
    for f in sorted((RS / rd).glob("*/returns_*.csv")) + sorted((RS / rd).glob("*/data/returns_*.csv")):
        try:
            d = pd.read_csv(f); r = pd.Series(pd.to_numeric(d.iloc[:, 1], errors="coerce").to_numpy(), pd.to_datetime(d.iloc[:, 0], utc=True).dt.tz_localize(None)).dropna()
        except Exception as e: continue
        S.append((str(f.relative_to(RS)), r))
print(len(S), "files")
out = []
for t in T.itertuples():
    m = re.findall(r"\d{4}(?:-\d{2}(?:-\d{2})?)?", t.window or ""); a = pd.Timestamp(m[0]) if m else None; b = pd.Timestamp(m[1]) + pd.offsets.MonthEnd(0) if len(m) > 1 and len(m[1]) == 7 else pd.Timestamp(m[1] + "-12-31") if len(m) > 1 and len(m[1]) == 4 else pd.Timestamp(m[1]) if len(m) > 1 else None
    best = []
    for n, r in S:
        if a is not None and (r.index[0] > a + pd.Timedelta(days=45)): continue
        x = r[(r.index >= (a or r.index[0])) & (r.index <= (b or r.index[-1]))]; s = stat(x, n)
        if s: best.append((abs(s[0] - t.year) / 5 + abs(s[1] - t.sharpe) / .1 + abs(s[2] - t.dd) / 2, n, *np.round(s, 2), str(r.index[0].date()), str(r.index[-1].date())))
    best.sort(); out.append((t.rule, t.year, t.sharpe, t.dd, *best[0]) if best else (t.rule,))
    print(t.rule.replace("crypto-", "c-"), t.year, t.sharpe, t.dd, "|", *[f"{x[0]:.1f} {x[1].replace('returns_', '')} {x[2]:.1f} {x[3]:.2f} {x[4]:.1f}" for x in best[:(1 if best and best[0][0] < .4 else 4)]])
pd.DataFrame(out).to_csv(env.HERE / "data" / "match.csv", index=False)
