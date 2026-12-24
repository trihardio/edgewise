"""The lab's side accounts (always in the market, 20 sessions) with the share count repaired, and the two halves of the corrected chain."""
import re, pathlib; HERE = pathlib.Path(__file__).resolve().parent
s = (HERE / "e1.py").read_text(encoding="utf-8"); exec(compile(s[:s.index("print(\"same version repaired")].replace("ns = dict(vars(K)); exec(s, ns); fixed = ns[\"run\"];", "ns = dict(vars(K)); exec(s, ns); fixed = ns[\"run\"]"), "e1", "exec"), G := dict(globals(), __file__=str(HERE / "e1.py")))
K, D, np, days, T0, top, APP, pd = (G[k] for k in ("K", "D", "np", "days", "T0", "top", "APP", "pd"))
for n, o in (("rolling choice of picks", np.load(D / "rolling_lean_30.npy")), ("the app's three", APP)):
    for t, run in (("as the lab ran it", K.run), ("repaired", G["fixed"])): K.show(f"{n}, {t}", run(o, 20, 1 / 20, start=2015, skip=True))
x = pd.read_csv(HERE / "returns_new_three_account_corrected.csv", index_col=0, parse_dates=True).ret; x.attrs["inv"] = 0.
for a, b in (("2016", "2020"), ("2021", "2026")): y = x[a:b]; y.attrs["inv"] = 0.; K.show(f"corrected chain {a} to {b}", y)
print("since 27 November 2026", round(100 * x["2026-11-27":].sum(), 1), "rows", len(x), x.index[0].date(), x.index[-1].date())
