"""Fourth family: the same yearly-refit scores in wider books (15 to 40 names), sold when the next report is not good or 25% under the high. Then the honest chain over
every family (first January that can choose is 2023), and `luck N`: the same chain with scores dealt to other companies that filed the same week."""
import sys, itertools
import numpy as np, pandas as pd
import book as B
from facts_map import prank
from chain import chain, fam
L = B.L


def family(e, rng=None, **kw):
    out = {}
    for n in ("fund", "all", "ens"):
        v = e["r_s_" + n]
        if rng is not None: v = v.groupby(e.time.dt.strftime("%G%V")).transform(lambda s: rng.permutation(s.to_numpy()))
        v = v.to_numpy()
        for q, tr, K, fr, tl in itertools.product((.7, .8, .9), ("none", "hi"), (15, 25, 40), (1, 10, 30), (0., .25)):
            out[f"{n}{q}|{tr}|{'t' if tl else ''}n|{K}|fresh{fr}"] = B.book(e, v, v >= q, K=K, hold=250, trail=tl, nextrep=True, trend=tr, fresh=fr, start="2021-01-04", **kw).astype("float32")
    return pd.DataFrame(out).astype("float64")


def ev(): e = pd.read_parquet(B.D / "model3.parquet"); e["s_ens"] = e[["r_s_fund", "r_s_all"]].mean(axis=1, skipna=False); return prank(e, ["s_ens"])


if __name__ == "__main__":
    e = ev()
    if sys.argv[1:2] == ["luck"]:
        rows = []
        for s in range(int(sys.argv[2])): F = family(e, np.random.default_rng(s)); rows.append([L.st(chain(F, k=k)[0])[m] for k in (1, 10, 30) for m in ("cagr", "sh")] + [L.cagr(F["2023":].mean(axis=1))])
        d = pd.DataFrame(rows, columns="top1 sh1 top10 sh10 top30 sh30 avg".split()); d.to_csv(B.D / "luck4.csv", index=False); print(d.describe(percentiles=[.5, .95]).round(2)); raise SystemExit
    F = family(e); F.astype("float32").to_parquet(B.D / "family4.parquet"); a = F["2023":]; print(F.shape)
    for k in (1, 10, 30): r, p = chain(F, k=k); print(B.line(f"family 4, top {k}", r)); print("   ", {y: v[0] for y, v in p.items()})
    print(B.line("family 4, average rule", a.mean(axis=1))); print("rules with a positive year:", {y: round((L.pd.DataFrame(F[F.index.year == y]).add(1).prod() > 1).mean(), 2) for y in range(2021, 2027)})
    f12 = fam(); own = [c for c in f12 if not c.startswith("RANDOM")]; A = pd.concat([f12[own].add_prefix("1:")["2021":], pd.read_parquet(B.D / "family3.parquet").astype("float64").add_prefix("3:"), F.add_prefix("4:")], axis=1).dropna(axis=1); print("all families", A.shape)
    for k in (1, 10, 30, 100): r, p = chain(A, k=k); print(B.line(f"all families, top {k}", r)); print("   ", {y: v[0] for y, v in p.items()})
    d = pd.DataFrame([(*c.split("|"), L.cagr(a[c]), L.st(a[c])["sh"]) for c in F], columns="score trend exit K fresh cagr sh".split())
    for co in (["trend", "exit"], "K", "fresh"): print(d.pivot_table(index="score", columns=co, values="cagr").round(1)); print(d.pivot_table(index="score", columns=co, values="sh").round(2))
