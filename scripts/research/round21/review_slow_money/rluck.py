"""Rupiah: plain mixes beside the account, and random fixed mixes at the account's swings."""
import pickle; from lib import *
X, V = pickle.load(open(ME / "data/rupiah.pkl", "rb")); my = pd.read_csv(ME / "data/rupiah.csv", index_col=0, parse_dates=True).ret; A = ["DIV", "SPX", "NDX", "GLD"]; Z = X["2006":]; R = Z[A].to_numpy(); c = Z.cash.to_numpy(); my = my.reindex(Z.index).fillna(0)
sd = (my - Z.cash).std(); at = lambda r: Z.cash + (r - Z.cash) * sd / (r - Z.cash).std(); ser = lambda w: pd.Series(R @ np.array(w) + c * (1 - sum(w)), Z.index)
for n, r in {"account": my, "equal four": ser([.25] * 4), "S&P": Z.SPX, "S&P+gold half": ser([0, .5, 0, .5]), "today's lab weights": ser([.19, .25, .12, .21]), "no gold thirds": ser([1/3, 1/3, 1/3, 0]), "basket": Z.DIV}.items(): print(f"{n:22s}", stats(r, Z.cash), "| equal swings", stats(at(r), Z.cash))
g = np.random.default_rng(3); W = g.dirichlet([1] * 4, 2000); z = [stats(at(ser(w)), Z.cash) for w in W]; m = stats(my, Z.cash)
for k in ("cagr", "sharpe"): print("random mixes better on", k, np.mean([a[k] > m[k] for a in z]))
print("smaller fall", np.mean([a["dd"] < m["dd"] for a in z])); print("without 2025", stats(my[my.index.year != 2025], Z.cash))
