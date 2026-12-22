from spread import *
P = binance_hl(U("2025-03-01"))
pd.to_pickle(P, D / "panel_bh_design.pkl")
print("coins", P["o_a"].shape, "days with both books", int((P["o_a"].notna() & P["o_b"].notna()).sum().sum()))
for N in (3, 7):
    m = emap(P, None, None, N)
    m.to_csv(HERE / f"map_hl_N{N}.csv", index=False)
    print("N", N); print(m.round(1).to_string(index=False))
s, gap = signal(P, 3)
print("days with |s|>16 by quarter:", (s.abs() > 16e-4).sum(axis=1).groupby(s.index.to_period("Q")).sum().to_dict())
print("mean s by quarter (bps/day):", (s * 1e4).stack().groupby(lambda i: i[0].to_period("Q")).mean().round(1).to_dict())
