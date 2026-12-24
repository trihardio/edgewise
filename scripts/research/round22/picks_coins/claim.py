"""The figures of the claim, from data/blind16_clean.parquet and the walked trades of its versions: yearly table, green shares, hit rate and average R of its trades."""
import sys

sys.argv = [sys.argv[0], "clean"]
import b6_family as b
from f1_book import *

R = pd.read_parquet(H / "data/blind16_clean.parquet")["2022":]
m = R.mean(axis=1)
m.rename("ret").rename_axis("date").to_csv(H / "returns_coin_pick_book.csv")
wk, mo = m.resample("W").sum(), m.resample("ME").sum()
print("claim", st(m), "| green", [round(100 * float((v > 0).mean()), 1) for v in (m, wk, mo)], "worst", [round(100 * float(v.min()), 1) for v in (m, wk, mo)], "weeks", len(wk))
print("without 2025", st(m[m.index.year != 2025])["cagr"], "| at 2x costs", st(pd.read_parquet(H / "data/blind16_clean_2x.parquet")["2022":].mean(axis=1)))
print("versions: worst and best a year", sorted(st(R[c])["cagr"] for c in R)[::15], "| Sharpe", sorted(st(R[c])["sharpe"] for c in R)[::15])
print("December 1 to 20:", round(100 * float((1 + m["2026-12":]).prod() - 1), 1), "| half years", {f"{a.year}H{1 + (a.month > 6)}": round(100 * float((1 + v).prod() - 1), 1) for a, v in m.groupby(pd.Grouper(freq="6MS"))})
l3 = lambda x: round(100 * float(1 - np.mean([np.cumprod(1 + 3 * np.concatenate([x[k:k + 20] for k in np.random.default_rng(s).integers(0, len(x) - 20, 55)])).min() > .5 for s in range(400)])), 1)
print("chance to lose half within 3 years: at 3x", l3(m.to_numpy()), "%, at 1x", round(100 * float(1 - np.mean([np.cumprod(1 + np.concatenate([m.to_numpy()[k:k + 20] for k in np.random.default_rng(s).integers(0, len(m) - 20, 55)])).min() > .5 for s in range(400)])), 1), "%; at 3x a year", st(3 * m)["cagr"], "fall", st(3 * m)["dd"])
sc = np.load(H / "data/blind_score_clean.npy")
_, t = run(sc=sc, stop=.98, target=.95, size="range")
t = t[(days[t.d] >= "2022-01-01") & t.net.notna()]
t["R"] = t.net / t.S
print("trades of one version", len(t), "won", round(100 * float((t.net > 0).mean()), 1), "% | average", round(100 * float(t.net.mean()), 2), "% net,", round(float(t.R.mean()), 4), "R | win", round(100 * float(t.net[t.net > 0].mean()), 1), "loss", round(100 * float(t.net[t.net <= 0].mean()), 1), "| long", round(100 * float((t.net[t.side > 0] > 0).mean()), 1), round(100 * float(t.net[t.side > 0].mean()), 2), "short", round(100 * float((t.net[t.side < 0] > 0).mean()), 1), round(100 * float(t.net[t.side < 0].mean()), 2), "| coins", t.i.nunique())
r = pd.read_csv(H / "data/flowmix_clean.csv", index_col=0, parse_dates=True).ret
r.rename_axis("date").to_csv(H / "returns_coin_picks_flow_score.csv")
print("hand-made score", st(r))
