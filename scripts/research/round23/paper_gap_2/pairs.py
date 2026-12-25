"""New version against old version of the same book, account against account: how long until paper can tell which is better?"""
import env
import numpy as np, pandas as pd
import accounts as ac
R = ac.load()
PAIRS = [("crypto-flow-book-v2-ban", "crypto-flow-book-v2"), ("crypto-big-money-lean-ban", "crypto-big-money-lean"), ("crypto-winner-picker-ban", "crypto-winner-picker"), ("crypto-lean-all-exchanges", "crypto-big-money-lean"),
         ("crypto-lean-okx", "crypto-big-money-lean"), ("crypto-venue-fade-all", "crypto-venue-fade"), ("crypto-crash-net-all", "crypto-crash-net"), ("idx-vote-early", "idx-vote-book"), ("idx-nine-do-not-hold", "idx-nine-books"),
         ("us-filing-drift-fast-hedged", "us-filing-drift-fast"), ("us-filing-drift-fresh-hedged", "us-filing-drift-fast-hedged"), ("us-filing-drift-fast", "us-filing-drift"), ("tw-sales-publication", "tw-sales-main"), ("crypto-weekend-snapback-late", "crypto-weekend-snapback"),
         ("crypto-flow-machine", "crypto-flow-book-v2"), ("us-snapback-shield", "us-discount-snapback")]
rows = []
for a, b in PAIRS:
    x = pd.concat([R[a], R[b]], axis=1).loc["2022":].dropna(); s = x.iloc[:, 0].std() / x.iloc[:, 1].std() if x.iloc[:, 1].std() else 1
    d = x.iloc[:, 0] - s * x.iloc[:, 1]; n = len(x) / ((x.index[-1] - x.index[0]).days / 365.25); m, v = d.mean() * n, d.std() * np.sqrt(n)      # at equal swings
    rows.append(dict(new=a, old=b, since=str(x.index[0].date()), corr=x.corr().iloc[0, 1], more_a_year=100 * m, swings=100 * v, t=m / v * np.sqrt(len(x) / n), years_if_half_is_true=(2.93 * v / (m / 2)) ** 2 if m > 0 else np.inf))
t = pd.DataFrame(rows); t.round(2).to_csv(env.HERE / "pairs.csv", index=False); print(t.round(2).to_csv(sep="|", index=False))
