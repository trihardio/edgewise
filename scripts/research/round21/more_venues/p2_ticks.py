"""Part 2, checked on single trades: gaps between Binance and Bybit in cascades with orders that arrive 2 or 5 seconds after the signal and pay the real bid and ask.
Coin-days are drawn at random from the minute-bar signals over 1% of p2_trade.py (at most 4 a day). Each second keeps the last price of trades that hit the bid and of trades that lifted the ask.
Signal in second s: bid on the dear venue against ask on the cheap one, less the normal gap (median of the last hour), over th. Fill: average price of the trades on the right side of the book in seconds
s+lag to s+lag+2, else the next one there is. Out when the middle gap is under a quarter of th, or after 2 hours, filled the same way."""
import gzip, io, sys, zipfile
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; D = H / "data"; (D / "tick").mkdir(exist_ok=True); sys.path.insert(0, str(H.parents[1] / "round20"))
from net import get
T = pd.read_parquet(D / "p2_T.parquet"); T = T[(T.src == "m1") & (T.th == .01) & (T.fl == "c") & ~T.key.str.contains("_(?:BTC|ETH|SOL|XRP|DOGE|BNB)USDT")]; T["sym"] = T.key.str.split("_").str[1]; T["d"] = T.day.dt.strftime("%Y-%m-%d")
u = T.groupby(["d", "sym"]).agg(n=("pnl", "size"), first=("t", "min")).reset_index().sample(frac=1, random_state=21); u = u[u.groupby("d").cumcount() < 4].head(int(sys.argv[1]))


def secs(t, px, q, buy, t0, n):
    """Per second: volume-weighted price of buys (paid the ask) and sells (hit the bid)."""
    s = (t - t0).astype(int); ok = (s >= 0) & (s < n); out = []
    for m in (buy, ~buy):
        k = ok & m; v = np.bincount(s[k], q[k], n); w = np.bincount(s[k], q[k] * px[k], n); out.append(np.where(v > 0, w / np.maximum(v, 1e-12), np.nan))
    return out


rows = []
for r in u.itertuples():
    f = D / f"tick/{r.d}_{r.sym}.npz"
    if not f.exists():
        try:
            by = r.sym if r.sym != "1000SHIBUSDT" else "SHIB1000USDT"
            a = zipfile.ZipFile(io.BytesIO(get(f"https://data.binance.vision/data/futures/um/daily/aggTrades/{r.sym}/{r.sym}-aggTrades-{r.d}.zip"))); a = pd.read_csv(a.open(a.namelist()[0]), header=None, usecols=[1, 2, 5, 6], low_memory=False)
            if isinstance(a.iloc[0, 0], str): a = a.iloc[1:]
            b = pd.read_csv(io.BytesIO(gzip.decompress(get(f"https://public.bybit.com/trading/{by}/{by}{r.d}.csv.gz"))), usecols=["timestamp", "side", "size", "price"])
        except Exception as e: print("no file", r.d, r.sym, str(e)[:80], flush=True); continue
        t0 = int(pd.Timestamp(r.d).timestamp()); n = 86400; a = a.astype(str); sell = a[6].str.lower().eq("true").to_numpy()               # buyer is the maker: the trade hit the bid
        A = secs(a[5].astype(float).to_numpy() / 1000, a[1].astype(float).to_numpy(), a[2].astype(float).to_numpy(), ~sell, t0, n); ts = b.timestamp.to_numpy(float); ts = ts / 1000 if ts[0] > 1e11 else ts
        B = secs(ts, b.price.to_numpy(float), b["size"].to_numpy(float), (b.side == "Buy").to_numpy(), t0, n); np.savez_compressed(f, z=np.array(A + B, "float64"))
    ask_a, bid_a, ask_b, bid_b = np.load(f)["z"]; k = np.nanmedian(ask_a) / np.nanmedian(ask_b)
    if abs(k - 1) > .5: ask_b, bid_b = ask_b * 10 ** np.round(np.log10(k)), bid_b * 10 ** np.round(np.log10(k))
    F = [pd.Series(x).ffill(limit=60).to_numpy() for x in (ask_a, bid_a, ask_b, bid_b)]; ma, mb = (F[0] + F[1]) / 2, (F[2] + F[3]) / 2; g = np.log(ma / mb); base = pd.Series(g).shift(180).rolling(3600, min_periods=600).median().to_numpy()

    def fill(x, i, side):
        """side 1: buy at the ask. The dearest second of the three for a buy, the cheapest for a sell would be the hard case; this takes their mean."""
        for j in range(i, min(i + 60, len(x)), 3):
            w = x[j:j + 3]
            if np.isfinite(w).any(): return np.nanmean(w)
        return np.nan
    for lag in (2, 5):
        for th in (.01, .02, .04):
            up, dn = F[1] / F[2] - 1 - base, 1 - F[0] / F[3] + base                    # sell Binance, buy Bybit; and the other way round
            i, S = 0, np.flatnonzero((up > th) | (dn > th))
            while len(z := S[S >= i]):
                s = z[0]
                if s > 86400 - 200: break
                d = 1 if up[s] > th else -1; j = s + lag; e1, e2 = (fill(bid_a, j, -1), fill(ask_b, j, 1)) if d == 1 else (fill(ask_a, j, 1), fill(bid_b, j, -1))
                w = np.flatnonzero(d * (g[j:j + 7200] - base[s]) < th / 4); x = min(j + (w[0] if len(w) else 7200) + lag, 86400 - 70); x1, x2 = (fill(ask_a, x, 1), fill(bid_b, x, -1)) if d == 1 else (fill(bid_a, x, -1), fill(ask_b, x, 1))
                pn = d * ((x2 / e2 - 1) - (x1 / e1 - 1)); rows.append((r.d, r.sym, lag, th, d, s, x - j, (up if d == 1 else dn)[s], d * (e1 / e2 - 1 - base[s]), pn - .0021)); i = x + 1
X = pd.DataFrame(rows, columns="d sym lag th side sec secs gap got net".split()).dropna(); X.to_parquet(D / "p2_ticks.parquet"); print("coin-days", u.shape[0], "days", u.d.nunique())
for (l, th), z in X.groupby(["lag", "th"]): print(f"lag {l}s over {th}: trades {len(z)}, days {z.d.nunique()}, gap seen {1e4 * z.gap.mean():.0f}, gap filled {1e4 * z.got.mean():.0f}, net {1e4 * z.net.mean():.0f} bps, median {1e4 * z.net.median():.0f}, won {100 * (z.net > 0).mean():.0f}%, worst {1e4 * z.net.min():.0f}, held {z.secs.median():.0f} s, day-average {1e4 * z.groupby('d').net.mean().mean():.0f}, without the best day {1e4 * z[z.d != z.groupby('d').net.sum().idxmax()].net.mean():.0f}")
