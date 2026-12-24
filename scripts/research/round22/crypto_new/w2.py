"""Grayscale's single-coin trusts (Coin Metrics): the premium of the share and new shares, as a sign for the coin itself. Hedged across the coins that have a trust."""
from base import *
P = Pan("2020-01-01"); x = pd.read_parquet(D / "grayscale.parquet"); x[["coin", "f"]] = x.k.str.split("_", n=1, expand=True); x["coin"] = x.coin.str.upper(); pv = lambda f: x[x.f == f].pivot_table(index="t", columns="coin", values="v", aggfunc="last").astype(float)
MP, NAV, SH, CS = pv("market_price"), pv("net_asset_value"), pv("shares_outstanding"), pv("coin_per_share"); keep = [c for c in SH.columns if c in P.coin]; prem = np.log(MP / NAV).reindex(columns=keep).where(lambda v: v.abs() < 5); H = (SH * CS).reindex(columns=keep); print(len(keep), keep, "\nwith shares by year", H.notna().any().sum(), H.groupby(H.index.year).apply(lambda g: int(g.notna().any().sum())).to_dict(), "with a price", prem.groupby(prem.index.year).apply(lambda g: int(g.notna().any().sum())).to_dict())
print("median premium by year", prem.groupby(prem.index.year).median().median(axis=1).round(2).to_dict()); lag = lambda d: P.fact(d.shift(1)); F = {}; lh = np.log(H.where(H > 0))
for n in (5, 20, 60): F[f"inflow{n}"] = lag(lh.ffill(limit=5) - lh.ffill(limit=5).shift(n)); F[f"prem_chg{n}"] = lag(prem.ffill(limit=5) - prem.ffill(limit=5).shift(n))
F["premium"] = lag(prem.ffill(limit=5)); U = {"all": P.uni(400, min_qv=1e5)}
def half(F, U, H):  # few names: rank weights, at least 6 names
    return sleeves(F, U, H, "rank", 6)
for k, f in F.items():
    for H_ in (7, 14, 28):
        for a in ("2021-04-01", "2024-10-15"):
            W = half(f, U["all"], H_); y = line(P, W, f"{k} H{H_} from {a[:4]}", a); s = st(y); log([["grayscale_trusts", f"{k}|{H_}|{a}", round(s["cagr"], 1), round(s["sh"], 2), round(s["dd"], 1), "", ""]])
