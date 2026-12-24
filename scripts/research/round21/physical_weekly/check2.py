"""Honest cover for the shares: the yearly choice over every basket looked at, failures included. Cash paid on the unhedged part. Position sizes on 100,000."""
import farm_book as FB
from farm_book import *
EX = dict(traders=["ADM", "BG", "ANDE"], barges=["KEX", "KEX"], rails=["UNP", "CNI", "CP", "CSX", "NSC"], meat=["TSN", "PPC", "HRL", "SEB"], ethanol=["GPRE", "REX", "ALTO"])
FB.BK.update({k: (v, "SPY") for k, v in EX.items()}); FB.FAM[:] = ["fert3", "fert_wide", "machines", "chem", *EX]
RR = pd.concat({b: (bs(*FB.BK[b])["x"] if b != "barges" else O_KEX) for b in FB.FAM for O_KEX in [RA["KEX"] - (RA["KEX"].rolling(250, min_periods=120).cov(RA.SPY) / RA.SPY.rolling(250, min_periods=120).var()).shift(1).clip(0, 2.5) * RA.SPY]}, axis=1); FB.R = RR.where(RR.abs() < .5)
FB.CO = pd.DataFrame(.0016, SD, FB.FAM); FB.HO = pd.DataFrame(.01 / 252, SD, FB.FAM); FB.BETA = pd.DataFrame({b: (RA[[n for n in dict.fromkeys(FB.BK[b][0]) if n in RA]].mean(axis=1).rolling(250, min_periods=120).cov(RA.SPY) / RA.SPY.rolling(250, min_periods=120).var()).shift(1).clip(0, 2.5) for b in FB.FAM})
V = FB.versions(); O_, pk = FB.pick(V); q = FB.fit(O_); say("every basket looked at, 162 versions, best third", FB.pay(q), FB.pay(q, 2.)); print({b: sum(k[0] == b for y in pk for k in pk[y]) for b in FB.FAM}); z = FB.fit(FB.pick(V, share=.1)[0]); say("  best tenth", FB.pay(z), FB.pay(z, 2.))
w = pd.read_parquet(D / "farm_w.parquet"); b4 = FB.BETA[w.columns]; net = (w * (1 - b4)).sum(axis=1); print("net money in the share book, mean", round(net["2001":].mean(), 3), "cash on it at 2% a year:", round(-net["2001":].mean() * 2, 2), "% a year; turnover a year x", round(w.diff().abs().sum(axis=1)["2001":].mean() * 252, 1), "beta", b4["2001":].mean().round(2).to_dict())
g = pd.read_parquet(D / "book_w.parquet"); print("grain turnover a year x", round(g.diff().abs().sum(axis=1).mean() * 252, 1), "last weights", g.iloc[-1].round(2).to_dict(), w.iloc[-1].round(2).to_dict())
