"""Returns files of the repaired book, t values, green days, halves, clean years."""
from run6 import *
z = np.load(W / "repaired_labfacts.npz"); d = pd.to_datetime(days[A0:]).strftime("%Y-%m-%d")
for n, r in (("", z["r"]), ("_hedged", z["h"])):
    pd.DataFrame({"date": d, "ret": np.round(r, 8)}).to_csv(H / f"returns_overlooked_results{n}_corrected.csv", index=False, encoding="utf-8"); x = r - BILL[A0:]; s = pd.Series(1 + r, pd.to_datetime(d)); g = [100 * (s.resample(f).prod() > 1).mean() for f in ("W", "ME")]; m = s.resample("ME").prod() - 1
    print(n or "plain", len(r), "days, over bills %.1f%% a year t %.2f | green days %.0f weeks %.0f months %.0f, worst day %.1f month %.1f" % (x.mean() * 25200, x.mean() / x.std() * len(x) ** .5, 100 * (r > 0).mean(), *g, 100 * r.min(), 100 * m.min())); a = np.flatnonzero(yr == 2025)[0] - A0; line("  2025-26 only, whole table", np.r_[np.zeros(0), r]) if 0 else print("   2025-26:", {k: round(v, 2) for k, v in st(r[a:]).items()}, "bills", round(st(BILL[A0:][a:])["cagr"], 1))
t = pd.read_parquet(W / "t6.parquet"); sc = t.sc.values
for k, nm in ((0, "even companies"), (1, "odd companies")): show("  " + nm, *grids(t, np.where(t.j % 2 == k, sc, np.nan)))
v = np.sort(pd.read_parquet(W / "bought6.parquet").r.values)[::-1]; print("sum of purchases", v.sum().round(1), "without the best 30", v[30:].sum().round(1))
