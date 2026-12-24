"""Rolling proof on the logged families: every January take the best rules of earlier days (Sharpe), trade the year, chain. best1 = one rule, top10 = ten best, equal parts."""
import numpy as np, pandas as pd
import book as B
L = B.L


def chain(F, first=2023, k=10, by="sh"):
    out, pick = [], {}
    for y in range(first, 2027):
        past = F[F.index.year < y]; s = past.mean() / past.std() * 243 ** .5 if by == "sh" else past.apply(L.cagr)
        c = s.replace([np.inf, -np.inf], np.nan).dropna().sort_values(ascending=False).index[:k]; pick[y] = list(c); out.append(F.loc[F.index.year == y, c].mean(axis=1))
    return pd.concat(out), pick


def fam(): return pd.concat([pd.read_parquet(B.D / f"{n}_2026.parquet") for n in ("family", "family2")], axis=1).astype("float64")


if __name__ == "__main__":
    F = fam(); rnd = [c for c in F if c.startswith("RANDOM")]; own = [c for c in F if c not in rnd]; print(len(own), "rules,", len(rnd), "random-report rules")
    for g, cols in (("reports", own), ("reports, no trend filter", [c for c in own if c.split("|")[1] == "none"]), ("random reports", rnd)):
        for k in (1, 10, 40):
            r, p = chain(F[cols], k=k); print(B.line(f"{g}, top {k}", r))
            if k == 1: print("   picks", {y: v[0] for y, v in p.items()})
    a = F.loc["2023":]; print(B.line("average of all rules", a[own].mean(axis=1))); print(B.line("average of random rules", a[rnd].mean(axis=1)))
    d = pd.DataFrame([(*c.split("|")[:2], L.cagr(a[c]), L.st(a[c])["sh"]) for c in F], columns="score trend cagr sh".split()); print(d.pivot_table(index="score", columns="trend", values=["cagr", "sh"]).round(2))
