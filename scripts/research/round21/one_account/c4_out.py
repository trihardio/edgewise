"""Return files of the shared coin account and the sameness check's input. The rolling chain comes from c2_books.py, the no-choice account from c3_final.py."""
from engine import *
s = pd.read_parquet(D / "series_perp.parquet"); f = pd.read_parquet(D / "final_series.parquet")
for nm, x in (("shared_coin_account", f["net"]), ("shared_coin_account_rolling_choice", s["equal money|rolling"]["2023":]), ("eleven_separate_accounts", f["separate"])): x.dropna().rename("ret").rename_axis("date").to_csv(ME / f"returns_{nm}.csv", float_format="%.8f"); line(nm, x)
g = s["equal money|rolling"]["2023":] - s["equal money|separate"]["2023":]; q = f["net"] - f["separate"]; h = f["net_rest"] - f["separate"]
print("rolling gain without its best year", round(g[g.index.year != g.groupby(g.index.year).sum().idxmax()].mean() * 36500, 2), "| netting gain worst year", round(q.groupby(q.index.year).sum().min() * 100, 2), "| days with any cancelling", int((q > 1e-9).sum()), "of", len(q)); x = s["equal money|rolling"]["2023":]; y = x[x.index.year != 2025]; line("rolling without 2025", y)
v = x.to_numpy(); rng = np.random.default_rng(1)
for L in (1, 2, 3): i = (rng.integers(0, len(v) - 20, (4000, 55))[:, :, None] + np.arange(20)).reshape(4000, -1)[:, :1095]; e = np.cumprod(1 + L * (v[i] - v.mean() * .5), 1); print(f"{L}x, half the edge gone, 3 years: chance of losing half {(e.min(1) < .5).mean():.4f}, middle result a year {100 * (np.median(e[:, -1]) ** (1 / 3) - 1):.1f}%")
import csv, glob
R_ = [];
for p in sorted(D.glob("trials*.csv")): t = pd.read_csv(p); t.insert(0, "file", p.stem); R_.append(t)
pd.concat(R_).to_csv(ME / "trials.csv", index=False); print("trials", sum(len(t) for t in R_))
