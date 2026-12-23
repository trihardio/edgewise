"""Last numbers for the report: Bitcoin at the same volatility over the same days, link between the three books, half-years, trades a year."""
from upfade import *
b = pd.Series(BTC[0][:NH // 24 * 24:24]).pct_change().shift(-1).fillna(0).values; o = {}
for n in ("kickoff_short", "upgrade_fade", "prize_fade"):
    f = pd.read_csv(Path(__file__).parent / f"returns_{n}.csv", parse_dates=["date"]).set_index("date").ret; o[n] = f; x = pd.Series(b, day.tz_localize(None)).reindex(f.index).fillna(0); k = f.std() / x.std(); print(n, st(f.values), "| Bitcoin at the same volatility", st((x * k).values), "corr", round(f.corr(x), 2), "| monthly wins", f"{100*(f.resample('ME').sum() > 0).mean():.0f}%", "active days", int((f != 0).sum()), {str(q)[:7]: round(100 * v, 1) for q, v in f.resample("2QS").sum().items()})
z = pd.DataFrame(o)["2024-01-19":"2026-12-21"].fillna(0); print(z.corr().round(2).to_string()); w = 1 / z.std(); p = (z * w / w.sum()).sum(axis=1); print("equal risk of the three", st(p.values), "scaled to 15% vol", st((p * .15 / (p.std() * 365 ** .5)).values), yrs(p.values, p.index.year.values))
u = pd.read_parquet(D / "up_all.parquet"); print("upgrade events a year", u.d.dt.year.value_counts().sort_index().to_dict(), "median $M a day", round(u.dv.median() / 1e6, 1), "under $5M", round((u.dv < 5e6).mean(), 2))
