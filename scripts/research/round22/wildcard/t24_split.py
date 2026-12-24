"""Which weekend moves are false? Facts other than price at Sunday 19:00 UTC: how busy the weekend was, who pushed (taker buys), funding, how much of the name's move Bitcoin explains, how many names moved together."""
from t01b_weekend import *
import warnings; warnings.filterwarnings("ignore"); W = Path(__file__).parent / "data"; H = pd.Timedelta(hours=1)
O, V, F = load(); O, V, F = O.asfreq("h"), V.asfreq("h").fillna(0), F.asfreq("h").fillna(0); TQ = {}
for s in O: x = pd.read_parquet(D / f"{s}.parquet", columns=["tq"]); x.index = pd.DatetimeIndex(x.index).tz_localize(None); TQ[s] = x[~x.index.duplicated()].tq
TQ = pd.DataFrame(TQ).reindex(O.index).fillna(0); tr = pd.read_parquet(W / "t20_bin_tr.parquet")
import json, urllib.request
def btc():
    f = W / "btc_1h.parquet"
    if not f.exists():
        r, t0 = [], 1767225600000
        while t0 < 1798100000000:
            x = json.loads(urllib.request.urlopen(urllib.request.Request(f"https://fapi.binance.com/fapi/v1/klines?symbol=BTCUSDT&interval=1h&limit=1000&startTime={t0}", headers={"User-Agent": "paper-research-reader"}), timeout=30).read())
            if not x: break
            r += [(q[0], float(q[1])) for q in x]; t0 = x[-1][0] + 3600000; time.sleep(.3)
        pd.DataFrame(r, columns=["t", "o"]).drop_duplicates("t").to_parquet(f)
    x = pd.read_parquet(f); return pd.Series(x.o.values, pd.to_datetime(x.t, unit="ms"))
import time; B = btc().reindex(O.index).ffill(); dO, dB = np.log(O).diff(24).iloc[::24], np.log(B).diff(24).iloc[::24]; rows = []
for f, s, m, r in zip(tr.f, tr.s, tr.m, tr.raw):
    sl = slice(f + H, f + 45 * H); wk = V.loc[sl, s].sum(); pre = V.loc[f - 24 * 14 * H:f, s].sum() / 14 * (45 / 24); past = (dO.index < f) & (dO.index > f - pd.Timedelta(days=60)); z = pd.concat([dO.loc[past, s], dB[past]], axis=1).dropna()
    be = np.cov(z.values.T)[0, 1] / z.iloc[:, 1].var() if len(z) > 12 else 0; bm = np.log(B.loc[f + 46 * H] / B.loc[f]); rows.append((wk / max(pre, 1), (TQ.loc[sl, s].sum() / max(wk, 1) - .5) * np.sign(m), F.loc[f - 8 * H:f + 46 * H, s].sum() * np.sign(m), be * bm * np.sign(m) / abs(m), be, abs(m)))
X = pd.DataFrame(rows, columns=["busy", "pushed by takers", "funding with move", "share BTC explains", "btc beta", "size of move"]); X["k"] = tr.groupby("f").s.transform("size").values; tr = tr.reset_index(drop=True); out = {}
print("trades", len(tr), "weekends", tr.f.nunique())
for c in X.columns:
    q = pd.qcut(X[c].rank(method="first"), 3, labels=["low", "mid", "high"]); a = []
    for l in ("low", "mid", "high"): w = tr[q == l].groupby("f").raw.mean(); a.append(f"{l} (to {X[c][q==l].max():.3g}) {tr.raw[q==l].mean()*1e4:+.0f}bp won {(tr.raw[q==l]>0).mean():.0%} by weekend {w.mean()*1e4:+.0f} t {t(w):.1f}")
    print(f"{c}: " + " | ".join(a), flush=True)
X.join(tr).to_parquet(W / "t24.parquet")
