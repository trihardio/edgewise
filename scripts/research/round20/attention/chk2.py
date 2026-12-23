"""Last dates of each part, biggest days, and the joint book without its best months"""
import pandas as pd
A = "scripts/research/round20/attention/"; rd = lambda f: pd.read_csv(A + f, index_col=0, parse_dates=True).ret
for f in ("out/idx3", "out/coin6", "out/us_book", "out/kr1"): d = pd.read_parquet(A + f + ".parquet"); print(f, d.index[0].date(), d.index[-1].date(), d.shape, "last day with a return", d.index[(d.abs().sum(axis=1) > 0)][-1].date())
x = rd("returns_watched_winners_3m.csv"); print(len(x), x.index[0].date(), x.index[-1].date(), "Dec 2026", round(100 * ((1 + x["2026-12"]).prod() - 1), 2))
c = rd("out/coin_roll5.csv"); print("coin best days", {str(k.date()): round(v, 3) for k, v in c.nlargest(6).items()}, "worst", c.nsmallest(3).round(3).tolist()); print("IDX best days", {str(k.date()): round(v, 3) for k, v in rd("returns_idx_watched_breakouts.csv").nlargest(6).items()})
w = ((1 + x).resample("ME").prod() - 1).sort_values(ascending=False); print("best months", {str(k.date())[:7]: round(v, 3) for k, v in w[:6].items()}); s = w[6:]; print("without the best 6 of", len(w), "months, a year:", round(((1 + s).prod() ** (12 / len(s)) - 1) * 100, 1))
print("coin views to", pd.read_parquet(A + "data/wiki_coin.parquet").d.max())
