"""Part 3, untouched coins: the lean on Gate's own perps that Binance did not trade that day. Gate prices and funding, filled a full day after the values close (the daily open at 00:00 is the
only price on file; the fill at once is shown beside it). 0.075% fee and 0.20% slippage a side."""
from p3lib import *
import re
R20 = H.parents[1] / "round20"; FULL = np.load(R20 / "review_insider_crypto/data/full.npz", allow_pickle=True); days = rl.days; ix = days + pd.Timedelta(days=1)
fg = pd.DataFrame(FULL["O"], pd.DatetimeIndex(FULL["grid"]), [re.sub(r"^1(?:000)+", "", str(c)[:-4]) for c in FULL["coins"]]); fg = fg.loc[:, ~fg.columns.duplicated()]; onbin = fg[fg.index.hour == 0].reindex(days).notna()
O, Q, F, T = {}, {}, {}, {k: {} for k in ("ttp", "tta", "ls")}
for p in sorted((H / "data/px_gate").glob("*.parquet")):
    c = p.stem; s = next((q for q in (H / f"data/gstat/{c}.parquet", R20 / f"insider_crypto/data/gate/{c}.parquet") if q.exists()), None); u = H / f"data/fund_gate/{c}.parquet"
    if s is None: continue
    x = pd.read_parquet(p); x.index = pd.to_datetime(x.t, unit="s"); O[c] = x.o.where(x.q > 0); Q[c] = x.q; z = pd.read_parquet(s).set_index("t"); z = z[~z.index.duplicated()]
    for k, n in (("ttp", "top_lsr_size"), ("tta", "top_lsr_account"), ("ls", "lsr_account")): T[k][c] = pd.to_numeric(z[n], errors="coerce").reindex(days)
    if u.exists(): y = pd.read_parquet(u); F[c] = pd.Series(y.r.astype(float).to_numpy(), (pd.to_datetime(y.t, unit="s") - pd.Timedelta(seconds=60)).dt.floor("D")).groupby(level=0).sum()
C = sorted(O); al = lambda d, i=days: pd.DataFrame(d).reindex(index=i, columns=C); P = al(O, pd.date_range(days[0], days[-1] + pd.Timedelta(days=3))); Q, F = al(Q), al(F, P.index)
rl.Z = {f"G_{k}": al(v).to_numpy("float64") for k, v in T.items()}; onb = onbin.reindex(columns=C, fill_value=False).to_numpy(); med = Q.rolling(30, min_periods=20).median(); s1 = len(days) - 4
fl = P.ffill(limit=30); print("coins", len(C), "with funding", int(F.notna().any().sum()))
for un, mk in {"not on Binance, over $0.5m": ~onb & (med > 5e5).to_numpy(), "not on Binance, over $2m": ~onb & (med > 2e6).to_numpy(), "on Binance too, Gate prices, over $2m": onb & (med > 2e6).to_numpy()}.items():
    n = mk[330:].sum(1); print("\n" + un, "coins a day", round(float(n.mean()), 1), "by year", {y: round(float(mk[days.year == y].sum(1).mean()), 1) for y in (2023, 2024, 2025, 2026)}, "| coins ever", int(mk.any(0).sum()))
    sig = rl.facts("G", mk)
    for lag in (2, 1):                                                                  # fill at the open of D + lag
        a, b = fl.shift(-lag).reindex(days), fl.shift(-lag - 1).reindex(days); r = np.nan_to_num((b / a - 1).to_numpy()); f = np.nan_to_num(F.shift(-lag).reindex(days).to_numpy()); can = P.shift(-lag).reindex(days).notna().to_numpy() & mk
        s0 = int(np.searchsorted(days, pd.Timestamp("2023-11-01"))); av = np.zeros(r.shape, "float32")

        def add(i, w): av.__iadd__(w / len(VERS))
        R = books(sig, r, f, can, s0, .00275, each=add); z = slice(s0, s1); i2 = days + pd.Timedelta(days=lag); act = np.abs(av).sum(1) > 0
        if act[z].sum() < 100: print("  too few coins"); continue
        x = pd.Series(rl.pnl(av, r, f, .00275)[0], i2)[z]; g = pd.Series(rl.pnl(av, r, f, 0)[0], i2)[z]; wk = (1 + x).resample("W").prod() - 1
        print("  fill", "a day late" if lag == 2 else "at once", sm(x), "| before costs", rl.stat(g)["cagr"], "| t", round(float(wk.mean() / wk.std() * len(wk) ** .5), 1), "| tops", tops(av[z], r[z], f[z]), "| versions above 0", int((R[z].sum(0) > 0).sum()), "| days with a book", int(act[z].sum()), flush=True)
