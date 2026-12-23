"""Stablecoin tide: is supply growing over the last n days? Alone and on top of trend, on BTC, ETH, alt50 and the round 19 rotation. Lags, thresholds, and dated copies."""
import sys, glob, json, os, numpy as np, pandas as pd
from lib import D, H, st, yr, log
from sig import load, stable
s = stable()["all"]; s = s.where(s > 0)
for f in sorted(glob.glob(sys.argv[1] + "/*.json")):
    try: x = json.load(open(f))
    except ValueError: print("bad", f); continue
    v = pd.Series({pd.Timestamp(int(r["date"]), unit="s").normalize(): r["totalCirculatingUSD"]["peggedUSD"] for r in x}); w = s.reindex(v.index); g, h = np.log(v).diff(7), np.log(w).diff(7); m = v.index >= "2018-06"; z = v.index[-1] - pd.Timedelta("120D")
    print(os.path.basename(f), "last", v.index[-1].date(), "level diff median %.2f%% max %.1f%%" % ((v / w - 1)[m].abs().median() * 100, (v / w - 1)[m].abs().max() * 100), "7d growth corr %.3f" % g[m].corr(h[m]), "same sign %.1f%%" % (((g > 0) == (h > 0))[m].mean() * 100), "last 120d corr %.2f sign %.0f%%" % (g[z:].corr(h[z:]), ((g > 0) == (h > 0))[z:].mean() * 100))
P = {k: load(k).PriceUSD for k in ("btc", "eth")}; rot = pd.read_csv(H.parents[1] / "round19/trend/returns_rotation.csv"); rot = pd.Series(rot.iloc[:, 1].to_numpy(), pd.to_datetime(rot.iloc[:, 0], utc=True).dt.tz_localize(None).dt.normalize()); alt = pd.read_parquet(D / "alt50.parquet").alt50
tr = lambda p: (sum((p > p.rolling(n).mean()) * 1. for n in (50, 100, 150, 200)) / 4).shift(1)  # noqa: E731
A = {"btc": (P["btc"].pct_change(), tr(P["btc"]), .0012), "eth": (P["eth"].pct_change(), tr(P["eth"]), .0012), "alt50": (alt, tr((1 + alt).cumprod()) * (tr(P["btc"]) >= .5), .0025), "rot": (rot, rot * 0 + 1, .0025)}; rows = []
def bt(w, r, c): w = w.reindex(r.index).fillna(0); return w * r.fillna(0) - c * w.diff().abs().fillna(0)
for k, (r, t, c) in A.items():
    r = r["2018-07":]; b = st(bt(t, r, c)); print(k, "hold", st(r), "| trend", b, yr(bt(t, r, c)))
    for n in (3, 7, 14, 30):
        for lag in (1, 2, 4, 8):
            g = (np.log(s).diff(n) > 0).shift(lag) * 1.; x = bt(t * g, r, c); a = bt(g, r, c); z = dict(name=f"{k} tide{n} lag{lag}", **st(x)); rows.append(z)
            if lag == 2 or n == 7: print("  n", n, "lag", lag, "with trend", {i: z[i] for i in ("cagr", "sh", "dd")}, "| alone", st(a)["cagr"], st(a)["sh"], st(a)["dd"], "|", yr(x) if lag == 2 and n in (7,) else "")
log("stablecoin tide", rows)
