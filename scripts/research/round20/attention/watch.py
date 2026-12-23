"""WATCHED WINNERS, final numbers. Each market runs its own chain (every January the five versions with the best Sharpe on all earlier days), money between markets once a month by inverse 126-day volatility.
Beside it: double cost (versions chosen at double cost too), the same without attention, buy and hold of the same markets joined the same way, one year left out, months, risk of halving at leverage, hedged parts."""
import sys; sys.dont_write_bytecode = True
from combo import *                                                                      # prints combo's own table first; pick, join, grid_, ATT, NO, A, N_, nz come from there
print("\n==== watch.py ====")
f8 = lambda n: nz(pd.read_parquet(ME / f"out/{n}.parquet")).astype("f8"); idxold = f8("idx11"); H = "2019-04"
def pick_old(M_, n, first): return pd.concat([M_.loc[M_.index.year == y, ser(pd.concat([idxold[M_.columns], M_[M_.index.year < y]])).sort_values(ascending=False).index[:n]].mean(axis=1) for y in range(first, 2027)])
X2 = {"idx": pick_old(f8("idx8_2x"), 5, 2019), "coin": pick(f8("coin6_2x"), 5, 2022), "us": pick(f8("us_book_2x"), 5, 2019), "kr": pick(f8("kr1_2x"), 5, 2019)}
spy = nz(pd.read_parquet(ME / "data/etf_o.parquet").SPY.dropna()); spy = (spy.shift(-1) / spy - 1).dropna()
import idx8 as G8
ihsg = pd.Series(np.nanmean(np.where(G8.un, np.nan_to_num(pd.DataFrame(G8.Cf).pct_change(fill_method=None).clip(-.35, .35).to_numpy()), np.nan), 1), G8.idx) if hasattr(G8, "un") else None
BH = {"idx": ihsg["2019":], "coin": f8("coin_passive").BTC["2022":], "us": spy["2019":], "kr": f8("kr_passive").ALL["2019":]}; BE = dict(BH, coin=f8("coin_passive").ALL["2022":], us=f8("us_book_base").ALL["2019":])
P2, PB, PE = grid_(X2), grid_(BH), grid_(BE); out = {}
for cols in (["idx", "coin", "us", "kr"], ["idx", "coin", "us"]):
    t = "+".join(cols)
    for nm, W in (("attention", A), ("  2x cost", P2), ("  no attention (kr: attention)", N_.assign(kr=A.kr)), ("  buy and hold, BTC SPY and equal stocks", PB), ("  buy and hold, equal names everywhere", PE)):
        x, w = join(W[cols], "iv"); x = x[H:]; out[(t, nm.strip())] = x; show(f"{t} {nm}", x, 261, "watched_final" if "buy" not in nm else None)
        if nm == "attention":
            y = (1 + x).groupby(x.index.year).prod() - 1; b = y.idxmax(); show(f"  without best year {b}", x[x.index.year != b], 261); show("  first half", x[:"2022"], 261); show("  second half", x["2023":], 261)
            m = (1 + x).resample("ME").prod() - 1; print("  months", len(m), "up", round((m > 0).mean(), 2), "worst", round(100 * m.min(), 1), "| t of the mean", round(ser(x) * len(x) ** .5, 2), "| weights", w[H:].mean().round(2).to_dict())
            rng = np.random.default_rng(3); L_ = x.to_numpy(); n = len(L_)
            for lev in (1, 1.5, 2, 3):
                z = lev * x - (lev - 1) * .06 / 261; half = 0
                for _ in range(2000): s = rng.integers(0, n - 21, 3 * 261 // 21 + 1); e = np.cumprod(1 + np.concatenate([z.to_numpy()[i:i + 21] for i in s])); half += (e / np.maximum.accumulate(np.r_[1, e])[1:]).min() < .5
                show(f"  {lev}x, financing 6%", z, 261); print("     chance of a halving within 3 years", round(half / 2000, 3))
# one line of alpha: against buy and hold of the same markets
for t in ("idx+coin+us+kr", "idx+coin+us"):
    x = out[(t, "attention")]; Z = np.column_stack([np.ones(len(x))] + [grid_(BE)[k][H:].fillna(0).to_numpy() for k in t.split("+")]); w5 = lambda a: a[: len(a) // 5 * 5].reshape(-1, 5, *a.shape[1:]).sum(1); yy, ZZ = w5(x.to_numpy()), w5(Z); b, *_ = np.linalg.lstsq(ZZ, yy, rcond=None); e = yy - ZZ @ b; se = np.sqrt(np.linalg.inv(ZZ.T @ ZZ)[0, 0] * e.var(ddof=ZZ.shape[1])); print(t, "alpha a year over the four markets", round(100 * b[0] * 261 , 1), "% t", round(b[0] / se, 2), "betas", b[1:].round(2))
# hedged: beta to the own index over the past 126 days, known the day before; coins short BTC perp, US short SPY, IDX and Korea cannot be hedged and stay long
def hedge(x, m):
    m = m.reindex(x.index).fillna(0); be = (x.rolling(126, min_periods=60).cov(m) / m.rolling(126, min_periods=60).var()).shift(1).fillna(0); return x - be * m - be.diff().abs().fillna(0) * 7e-4
hc = hedge(A.coin.dropna(), PB.coin.fillna(0)); hu = hedge(A.us.dropna(), PB.us.fillna(0)); show("coin part minus BTC", hc, 261, "watched_hedged"); show("US part minus SPY", hu, 261, "watched_hedged")
W = A.assign(coin=hc, us=hu)
for cols in (["coin", "us"], ["idx", "coin", "us"], ["idx", "coin", "us", "kr"]): x, _ = join(W[cols], "iv"); show(f"hedged {'+'.join(cols)}", x[H:], 261, "watched_hedged")
# US with a trend switch, chosen from both sets each January
R = f8("us_book_reg"); D = f8("us_book"); show("US, versions with SPY 200-day switch only", pick(R, 5, 2019), 252, "us_reg"); show("US, both sets on the menu", pick(pd.concat([D, R], axis=1), 5, 2019), 252, "us_reg"); show("US, as is", pick(D, 5, 2019), 252)
for t, n in (("idx+coin+us+kr", "watched_winners_4m"), ("idx+coin+us", "watched_winners_3m")): out[(t, "attention")].rename("ret").rename_axis("date").to_csv(ME / f"returns_{n}.csv")
