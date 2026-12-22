"""Repair the lab's Buy-NO panel: big markets get their real last trade, real dollars traded so far and real trade count on that Thursday. Then redo the yearly choice."""
import sys, json, itertools, numpy as np, pandas as pd, pathlib
H = pathlib.Path(__file__).resolve().parent; LAB = pathlib.Path(sys.argv[1]); sys.path.insert(0, str(LAB))
import os; os.chdir(LAB)
import pm_roll as R, pm_real as P
B = {}
for l in open(H / "data" / "big.jsonl"):
    x = json.loads(l)
    for w in x["rows"]: B[(x["id"], w[0])] = w
r0 = R.r.reset_index(drop=True); big = r0["cum"] == 1e6; k = list(zip(r0.id, r0.ts)); have = pd.Series([a in B for a in k], r0.index) & big
print("big rows", big.sum(), "with real trades", have.sum(), "| chosen-cell big rows covered", round(have[big & r0["last"].between(.2, .5) & r0.H.between(10, 45)].mean(), 3))
g = pd.DataFrame([B[a] if h else [np.nan] * 8 for a, h in zip(k, have)], r0.index, columns="t last age cum k7 first tfirst fill50".split(), dtype=float)
hot = have & r0["last"].between(.2, .5) & r0.H.between(10, 45)
print("big rows in 20-50c, 10-45d: under $5,000 traded that day", round((g["cum"][hot] < 5000).mean(), 3), "| under 3 trades", round((g.k7[hot] < 3).mean(), 3), "| last trade minus stored price, cents: mean", round(((g["last"] - r0["last"])[hot]).mean() * 100, 2), "median", round(((g["last"] - r0["last"])[hot]).median() * 100, 2))
print("   yes share: under $5,000", round(r0.win[hot & (g["cum"] < 5000)].mean(), 3), "over", round(r0.win[hot & (g["cum"] >= 5000)].mean(), 3))
fx = r0.copy()
for c in ("last", "cum", "k7"): fx.loc[have, c] = g.loc[have, c]
fx.loc[have, "base"] = g.loc[have, "first"]; fx.loc[have, "tin"] = g.loc[have, "tfirst"].fillna(fx.ts + 3 * 86400); fx.loc[have, "nofill"] = g.loc[have, "first"].isna(); fx = fx[fx.k7 >= 3]
def run(rr, nm, pay=True, keep=None, out=None, stakes=(.015,), extras=(0., .01, .02)):
    R.r = rr; M = {c: R.cell(*c) for c in itertools.product(R.BAND, R.HZ, R.KIND, R.MC)}
    if pay: M = {c: z.assign(base=P.pay(z)) for c, z in M.items()}
    parts, names, tops = [], [], []
    for y in (2025, 2026):
        cut = pd.Timestamp(f"{y}-01-01").timestamp(); sc = {c: R.score(z, cut) for c, z in M.items()}; o = sorted(sc, key=sc.get)[::-1]; c = keep[y] if keep else o[0]; tops.append(o[:10]); names.append((y, "/".join(map(str, c)), round(sc[c], 2))); z = M[c]; parts.append(z[(z.ts >= cut) & (z.ts < cut + 365 * 86400)])
    Z = pd.concat(parts).drop_duplicates("id"); q = R.roi(Z); e = q.groupby(Z.ev).mean(); print(f"\n== {nm}: {names} bets {len(Z)} events {len(e)} a bet {e.mean() * 100:.2f}% t {e.mean() / e.std() * len(e) ** .5:.2f}")
    for st in stakes:
        for x in extras:
            s, u = R.account(Z, x, st); qd = R.rep(s, f"   stake {st} +{x * 100:.0f}c", u)
            if out and x == 0 and st == stakes[0]: qd.rename("ret").rename_axis("date").round(6).to_csv(H / out)
    return Z, M, tops
CH = {2025: ("20-50", "10-45d", "all", 5000), 2026: ("35-50", "10-45d", "all", 5000)}
if __name__ == "__main__":
    run(r0, "lab as is", keep=CH, stakes=(.015, .025), extras=(0.,))
    Z, _, _ = run(fx, "real big-market data, lab's cells", keep=CH, stakes=(.015, .025), extras=(0., .01)); Z["roi"] = R.roi(Z); Z["b"] = Z.vol > 3e5; print(Z.groupby(["y", "b"]).agg(n=("roi", "size"), roi=("roi", "mean"), last=("last", "mean"), yes=("win", "mean")).round(3).to_string())
    Z, M, tops = run(fx, "real big-market data, choice redone", out="returns_polymarket_no_fixed.csv"); Z.to_parquet(H / "data" / "Zfix.parquet")
    a = []
    for k in range(10):
        pr = []
        for y, o in zip((2025, 2026), tops): cut = pd.Timestamp(f"{y}-01-01").timestamp(); z = M[o[k]]; pr.append(z[(z.ts >= cut) & (z.ts < cut + 365 * 86400)])
        s, _ = R.account(pd.concat(pr).drop_duplicates("id")); a.append(round((s.iloc[-1] ** (365.25 / len(s)) - 1) * 100, 1))
    print("cagr of rank 1..10:", a, "median", np.median(a))
    for y, o in zip((2025, 2026), tops): print(y, [("/".join(map(str, c))) for c in o[:4]])
    f2 = fx[np.where(fx.vol > 3e5, ~fx.nofill.fillna(False).astype(bool), fx.no_px.notna())]
    run(f2, "real next NO taker price, choice redone", pay=False); run(f2, "real next NO taker price, lab's cells", pay=False, keep=CH)
    f3 = f2.assign(cum=f2["cum"]); fy = fx[~(fx.id.isin(set(fx[fx.vol > 5e6].id) - set(k0[0] for k0 in B)))]; run(fy, "uncovered >$5M markets dropped, choice redone"); run(r0[r0.vol <= 3e5], "big markets left out, choice redone")
    d = P.d; print("depth: no $50 fill in book", round(d["50"].isna().mean(), 3), "cost c by last band", d.groupby(pd.cut(d["last"], [0, .2, .35, .5])).c.agg(["size", "mean", "median"]).round(3).to_dict("index"), "vol>50k, 20-50c:", d[(d.vol > 5e4) & (d["last"] >= .2)].c.agg(["size", "mean", "median"]).round(4).to_dict(), "5-50k:", d[d.vol.between(5e3, 5e4) & (d["last"] >= .2)].c.agg(["size", "mean", "median"]).round(4).to_dict())
