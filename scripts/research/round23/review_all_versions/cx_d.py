"""What happened on the days that make the gain, and on the days where my engine and the lab's part."""
from cx_a import *
pd.set_option("display.width", 200); out = {}
for n in (1, 5):
    L = []; r = account(best(n), "2021-01-01", log=L); L = pd.DataFrame(L, columns="day coin s p part S0 S1 P0 P1 fund gone forced".split()); out[n] = L
    print(n, "forced", int(L.forced.sum()), "gone", int(L.gone.sum()), "gone by year", L[L.gone].groupby(L.day.dt.year).size().to_dict())
for d in ("2026-02-08", "2026-02-09", "2024-03-01"):
    for n in (1, 5):
        x = out[n][out[n].day == d]; x = x.reindex(x.part.abs().nlargest(4).index); print(d, n); print(x.drop(columns="day").round(5).to_string(index=False))
c = {n: out[n].groupby("coin").part.sum() * 36500 / len(r) for n in out}; q = c[5].sub(c[1], fill_value=0).sort_values()
print("gain by coin before costs, points a year:", q.tail(6).round(2).to_dict(), q.head(4).round(2).to_dict())
lab = pd.read_csv(ROOT / "scripts/research/round23/all_versions/returns_small_coin_carry_five.csv", index_col=0, parse_dates=True).iloc[:, 0].tz_localize("UTC"); g = (r - lab).dropna()
print("mine minus lab, largest days", {str(k.date()): round(100 * v, 2) for k, v in g.reindex(g.abs().nlargest(8).index).items()}, "by year", (g.groupby(g.index.year).sum() * 100).round(2).to_dict())
