"""After the sealed read of book A only: why it failed. Descriptive; no rule may be chosen from this."""
from checks import *
import final
P = final.get("A", U("2026-12-01"), True)
pd.to_pickle(P, D / "panel_bb_all.pkl")
Q = {k: v.loc["2023-11-01":] for k, v in P.items()}
for N in (3, 7):
    print("N", N); print(emap(Q, None, None, N, (1, 3, 7, 14)).round(1).query("spread in ('4-8','8-16','16-1e+09')").to_string(index=False))
t = pd.read_csv(HERE / "trades_A_sealed.csv", parse_dates=["t", "out"])
t = t[t.t >= "2024-01-01"]
t["short"] = np.where(t.side > 0, "binance", "bybit")
t["neg"] = [P["fund_a"][c].shift(1).rolling(7).mean().get(d, np.nan) < 0 for c, d in zip(t.coin, t.t)]
print(t.groupby("neg").agg(n=("net", "size"), win=("net", lambda v: (v > 0).mean() * 100), net=("net", lambda v: v.mean() * 100), fund=("fund", lambda v: v.mean() * 100), gap=("gap", lambda v: v.mean() * 100), s=("s", "median"), days=("days", "median")).round(2))
print(t.sort_values("net")[["t", "coin", "short", "s", "gap0", "fund", "gap", "net", "days"]].round(3).iloc[[0, 1, 2, 3, 4, 5, -4, -3, -2, -1]].to_string(index=False))
