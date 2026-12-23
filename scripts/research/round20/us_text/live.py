"""Write the survivor's returns, show the types in force, today's open shorts with IBKR's real fee, what the book adds on top of SPY, and test that the free daily feed answers (SEC full-text search, 8-K item codes)."""
from final import *
import datetime as dt
z = np.load(W / "chain.npz"); t, ch, c2 = z["t"], z["ch"], z["c2"]; pd.DataFrame({"date": days[t], "ret": ch}).to_csv(H / "returns_paper_sellers.csv", index=False)
print("chain", stats(ch, t)[0][27:]); r = pd.Series(ch); worst = min(np.prod(1 + ch[i:i + 252]) - 1 for i in range(0, len(ch) - 252, 5)); print("worst 12 months %.1f%%" % (100 * worst), "| months up %.0f%%" % (100 * (pd.Series(ch, pd.DatetimeIndex(days[t])).resample("ME").apply(lambda v: np.prod(1 + v) - 1) > 0).mean()))
rng = np.random.default_rng(0)
def ruin(x, lev, n=2000, yrs=5):
    b = 21; L = len(x) // b; m = x[:L * b].reshape(L, b) * lev; s = m[rng.integers(0, L, (n, yrs * 12))].reshape(n, -1); eq = np.cumprod(1 + s, 1); return 100 * (eq.min(1) < .5).mean()
spy = B["SPY"][t]
for l, x in (("book 1x", ch), ("book 2x", 2 * ch), ("book 3x", 3 * ch), ("SPY", spy), ("SPY + book 1x", spy + ch), ("SPY + book 0.5x", spy + .5 * ch), ("SPY from 2017", spy[yr[t] >= 2017]), ("SPY + book from 2017", (spy + ch)[yr[t] >= 2017])): s = stats(x)[1]; print(f"{l:22s} cagr {s['cagr']:.1f} sharpe {s['sh']:.2f} dd {s['dd']:.0f} chance of losing half in 5 years {ruin(x, 1):.1f}%")
e, A, F3 = pool(); p, S = book(e, A, F3, (2.5, .02), 63); d = S["trades"]; print("trades", len(d), "avg net on notional %.2f%%" % (100 * ((d.pnl + d.hpnl) / d.w).mean()), "avg R", "no stop"); print("in force 2027:", "; ".join(f"{b[2]} ({b[1]}%)" for b in rule(e, A, 2027, 2.5, .02)))
b = pd.read_csv(W / "borrow/usa_2026-12-23.txt", sep="|", skiprows=1, dtype=str); b.columns = [c.strip("#") for c in b.columns]; b = b[b.CUR == "USD"]; b["fee"] = pd.to_numeric(b.FEERATE, errors="coerce"); fx = b.assign(s=b.SYM.str.replace(" ", "-")).dropna(subset=["fee"]).drop_duplicates("s").set_index("s").fee
o = d[(d.k + d.days >= T - 1) & (LAST[d.j] >= T - 3)].copy(); o["sym"] = YS[o.j.values]; o["fee"] = o.sym.map(fx); print("open today", len(o), "gross %.2f" % S["gross"][-1], "| real fee mean %.1f%% median %.2f%% over 3%%: %d over 30%%: %d missing: %d" % (o.fee.mean(), o.fee.median(), (o.fee > 3).sum(), (o.fee > 30).sum(), o.fee.isna().sum()), "| charged %.1f%%" % (100 * F3[T - 1, o.j.values].mean())); print(" ".join(o.sort_values("k").sym.tail(25).astype(str)))
from fts import js
q = js("https://efts.sec.gov/LATEST/search-index?q=%22unregistered%22&forms=8-K&dateRange=custom&startdt=2026-12-22&enddt=2026-12-22"); h = q["hits"]["hits"]; print("feed test: hits", q["hits"]["total"]["value"], "| first:", h[0]["_source"]["adsh"], h[0]["_source"].get("items"), h[0]["_source"]["file_date"])
