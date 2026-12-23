"""Lab grids through my chain and join; then swap one part at a time."""
from joint import *
O_ = AT.parent / "out"; f = lambda n: pd.read_parquet(O_ / f"{n}.parquet").astype("f8")
def nz(x):
    i = pd.DatetimeIndex(x.index); x.index = i.tz_localize(None) if i.tz is not None else i; return x
I, Io, Cn, U = nz(f("idx3")), nz(f("idx11")), nz(f("coin6")), nz(f("us_book")); print({n: (x.shape, str(x.index[0].date()), str(x.index[-1].date())) for n, x in dict(idx=I, idxold=Io, coin=Cn, us=U).items()})
print("family mean Sharpe lab", {n: round(float(x.apply(lambda v: st(v, a)["sr"]).mean()), 2) for n, x, a in (("idx", I, 245), ("idxold", Io, 245), ("coin", Cn, 365), ("us", U, 252))})
L = {"idx": picks(I, 2019, Io[I.columns]), "coin": picks(Cn.apply(wd), 2022), "us": picks(U, 2019)}; M, G = load(); lab = pd.read_csv(AT.parent / "returns_watched_winners_3m.csv", parse_dates=["date"]).set_index("date").ret
x = join(L, vol_own=False)[0]; line("lab grids, my chain and join", x, 261); print("corr with lab file", round(pd.concat([x, lab], axis=1).dropna().corr().iloc[0, 1], 4))
for n in L: line(f"lab {n}", L[n][0]["2019-04":], 261); line(f"mine {n}", M[n][0]["2019-04":], 261); a = pd.concat([L[n][0], M[n][0]], axis=1).dropna(); print("   corr day", round(a.corr().iloc[0, 1], 3)); line(f"lab book with my {n}", join({**L, n: M[n]}, vol_own=False)[0], 261)
line("lab idx without 2008-13", picks(I, 2019)[0]["2019-04":], 261); line("lab book, idx without 2008-13", join({**L, "idx": picks(I, 2019)}, vol_own=False)[0], 261); line("my book, idx without 2008-13", join({**M, "idx": picks(G["idx"], 2019)})[0], 261)
K = nz(f("kr1")); a = K.mean(axis=1); print("Korea all versions, Sharpe on earlier days", {y: round(st(a[a.index.year < y], 246)["sr"], 2) for y in range(2018, 2027)}); kr = picks(K, 2019); line("lab Korea", kr[0]["2019-04":], 261); line("my book + lab Korea", join({**M, "kr": kr})[0], 261); line("lab book + lab Korea", join({**L, "kr": kr}, vol_own=False)[0], 261)
print("gate, mine:", {n: {y: round(st(G[n][G[n].index.year < y].mean(axis=1))["sr"], 2) for y in range(2018, 2027) if (G[n].index.year < y).sum() > 100} for n in G})
for n in (1, 3, 10, 40): line(f"mine, best {n} a year", join({"idx": picks(G["idx"], 2019, rd("idx_grid_old")[G["idx"].columns], n), "coin": picks(G["coin"], 2022, n=n), "us": picks(G["us"], 2019, n=n)})[0], 261)
al = {n: (G[n].mean(axis=1)["2022" if n == "coin" else "2019":], {y: G[n].mean(axis=1) for y in range(2019, 2027)}) for n in G}; line("mine, all versions averaged", join(al)[0], 261)
