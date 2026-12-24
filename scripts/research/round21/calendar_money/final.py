"""Final books with shares really held: whole shares, a trade only when the weight is off by more than 5 points, every trade charged. Writes returns_*.csv."""
import numpy as np, pandas as pd, cal, book, warnings; warnings.filterwarnings("ignore")
from book import I, r, O, C, bill, st, sh
HERE = cal.D.parent
raw = pd.read_parquet(cal.D.parents[2] / "round19/us_leverage/data/yahoo.parquet"); raw = raw.loc[:, raw.columns.get_level_values(0) == "Close"].droplevel(0, axis=1).reindex(I)
def sim(W, start, at="close", fee=.0005, cash0=10_000., borrow=.005, band=.05, whole=True):
    """W: target weights known before the fill. Fill at the close of d-1 (or the open of d) for the position of session d."""
    f = list(W); P = (C if at == "close" else O)[f]; M = C[f]; lots = {s: (raw[s] / C[s]).ffill() if s in raw else pd.Series(1., I) for s in f}
    n = dict.fromkeys(f, 0.); cash = cash0; eq = []; tr = 0; days = I[I >= start]; k0 = I.get_loc(days[0]); Pv, Mv, Wv = P.ffill().values, M.ffill().values, W.reindex(I).fillna(0).values; wprev = np.zeros(len(f)); lt = np.column_stack([lots[s].values for s in f]); q = np.zeros(len(f)); bl = bill.values; last = cash0
    for i in range(k0, len(I)):
        px = Pv[i - 1] if at == "close" else Pv[i]; px = np.where(np.isnan(px), 0, px); e = cash + (q * px).sum(); w = Wv[i]; now = q * px / e
        go = (np.abs(w - now) > band) | ((w == 0) & (q != 0)) | (np.sign(w) != np.sign(now)) & (w != 0)
        for j in np.where(go & (px > 0))[0]:
            u = lt[i - 1, j] if whole else 1.; tgt = w[j] * e / px[j]; tgt = np.trunc(tgt / u) * u if whole and u > 0 else tgt; d = tgt - q[j]; c = abs(d) * px[j] * fee; cash -= d * px[j] + c; q[j] = tgt; tr += abs(d) * px[j] / e
        mk = np.nan_to_num(Mv[i]); sv = -(np.minimum(q, 0) * mk).sum(); free = max(0., cash - 2 * sv); cash += free * bl[i] - sv * borrow / 252; v = cash + (q * mk).sum(); eq.append(v); 
    e = pd.Series(eq, I[k0:]); x = e.pct_change(); x.iloc[0] = e.iloc[0] / cash0 - 1; return x, tr / (len(x) / 252)
def trades(w, x):
    """each unbroken stretch long or short: its return on the account"""
    s = np.sign(w); g = (s != s.shift()).cumsum(); t = x.groupby(g).sum()[s.groupby(g).first() != 0]; return t
if __name__ == "__main__":
    rows = {}
    c20, c1, call = (pd.read_parquet(cal.D / f"clock{p}.parquet").reindex(I).fillna(0) for p in (20, 1, 216)); q = pd.read_parquet(cal.D / "qw10.parquet").reindex(I).fillna(0)
    u = pd.concat([c20, q], axis=1); u = u.div(u.abs().sum(axis=1).clip(lower=1), axis=0); tmf = (c20.TLT / 3).to_frame("TMF")
    for n, W, s, bo in (("auction_clock", c20, "2008-01-01", .005), ("auction_clock_all", call, "2008-01-01", .005), ("auction_clock_one", c1, "2008-01-01", .005), ("auction_clock_tmf", tmf, "2010-01-01", .03), ("date_account", u, "2010-01-01", .005)):
        x, tn = sim(W, s, borrow=bo, band=.05 if n != "auction_clock_tmf" else .02); x2, _ = sim(W, s, fee=.001, borrow=bo, band=.05 if n != "auction_clock_tmf" else .02); xo, _ = sim(W, s, at="open", borrow=bo, band=.05 if n != "auction_clock_tmf" else .02)
        print(f"\n{n}: {st(x)}\n   2x cost {st(x2, 0)}\n   open fills {st(xo, 0)}\n   turnover a year {tn:.0f}, ends {x.index[-1].date()}, worst day {x.min():.1%}, best day {x.max():.1%}"); x.rename("ret").rename_axis("date").to_csv(HERE / f"returns_{n}.csv", float_format="%.7f")
        if W.shape[1] == 1:
            t = trades(W.iloc[:, 0][s:], x - bill.reindex(x.index)); sg = np.sign(W.iloc[:, 0][s:]); g = (sg != sg.shift()).cumsum(); first = sg.groupby(g).first(); first = first[first != 0]; print(f"   trades {len(t)}: up {(t > 0).mean():.0%}, average {t.mean():.2%}, t {t.mean() / t.std() * len(t) ** .5:.1f}; long {len(t[first > 0])} avg {t[first > 0].mean():.2%}, short {len(t[first < 0])} avg {t[first < 0].mean():.2%}")
        z = x.values; b = np.random.default_rng(3); bs = np.array([np.prod(1 + z[(b.integers(0, len(z), 48)[:, None] + np.arange(21)).ravel() % len(z)][:1008]) - 1 for _ in range(3000)]); half = lambda lev: np.mean([(np.cumprod(1 + lev * z[(b.integers(0, len(z), 60)[:, None] + np.arange(21)).ravel() % len(z)]).min() < .5) for _ in range(2000)]); print(f"   5-year chance of ever being down by half: 1x {half(1):.1%}, 2x {half(2):.1%}, 3x {half(3):.1%}; chance of a losing 4 years {np.mean(bs < 0):.0%}")
    h = r.TLT["2008":]; x = pd.read_csv(HERE / "returns_auction_clock.csv", index_col=0, parse_dates=True).ret; k = x.std() / h.std(); print("\nTLT held at the same swings", st(k * h + (1 - k) * bill["2008":], 0)); print("correlation with TLT", round(x.corr(h), 2), "SPY", round(x.corr(r.SPY["2008":]), 2)); d = pd.read_csv(HERE / "returns_date_account.csv", index_col=0, parse_dates=True).ret; s = r.SPY["2010":]; k = d.std() / s.std(); print("SPY held at the date account's swings", st(k * s + (1 - k) * bill["2010":], 0), "| corr", round(d.corr(s), 2))
