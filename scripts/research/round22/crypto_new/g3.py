"""Follow the forced side: normalisations, windows, holds; sameness of the plain version."""
from g2 import *
F, UU = {}, {"100": P.uni(100), "50": P.uni(50), "150nm": P.uni(150, memes=False)}
V = x.pivot_table(index="t", columns="coin", values="long_users", aggfunc="last")
px = pd.DataFrame(P.qv, P.idx, P.coin); px = px.loc[:, ~px.columns.duplicated()]
for n in (3, 7, 14, 21, 30, 45, 60):
    l, s = L.rolling(n, min_periods=max(1, n // 2)).sum(), S.rolling(n, min_periods=max(1, n // 2)).sum(); o = O.rolling(n, min_periods=1).mean().where(lambda v: v > 1e4)
    F[f"oi{n}"] = -P.fact((l - s) / o)
    F[f"share{n}"] = -P.fact((l - s) / (l + s + 1000))
    F[f"daysgn{n}"] = -P.fact(np.sign(L - S).rolling(n, min_periods=max(1, n // 2)).mean())
    q = px.reindex(index=l.index, columns=l.columns).rolling(n, min_periods=1).mean(); F[f"vol{n}"] = -P.fact((l - s) / q.where(q > 1e5))
    F[f"zsum{n}"] = -P.fact(((L - S) / (L + S).rolling(60, min_periods=20).mean().shift(1).clip(lower=500)).clip(-10, 10).rolling(n, min_periods=max(1, n // 2)).mean())
if __name__ == "__main__":
    out = sweep(P, "follow_forced_side_gate", F, UU, Hs=(3, 7, 14, 28), a="2023-10-25")
    r = out["oi14|100|fifth|14"]; r.rename("ret").rename_axis("date").to_csv(D / "tmp_follow.csv")
