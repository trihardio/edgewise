"""Same stock, two round-the-clock perps: Hyperliquid builder venue against Binance. Collect the funding gap, hedged. Decide on the last 72 hours of funding, trade next hour."""
import json, glob
from tf import *
P = hourly({x["underlyingType"] for x in META.values()}); O, F = P["o"], P["fund"].fillna(0); ALIAS = {"SKHX": "SKHYNIXUSDT", "SMSN": "SAMSUNGUSDT", "GOLD": "XAUUSDT", "SILVER": "XAGUSDT", "BRENTOIL": "BZUSDT", "SP500": "SPYUSDT", "XYZ100": "QQQUSDT", "NATGAS": "NATGASUSDT", "COPPER": "COPPERUSDT", "PLATINUM": "XPTUSDT", "ANT": "ANTHROPICUSDT", "HYUNDAI": "HYUNDAIUSDT"}
def load():
    H = {}
    for f in glob.glob("data/hip3/*.json"):
        n = f.split("/")[-1][:-5].split("_")[1]; b = ALIAS.get(n, n + "USDT")
        if b not in O: continue
        d = json.load(open(f)); c = pd.DataFrame(d["1h"], columns=list("tohlcv")).astype(float).set_index("t"); c.index = pd.to_datetime(c.index, unit="ms", utc=True); u = pd.DataFrame(d["fund"], columns=["t", "r", "p"]).astype(float); u.index = pd.to_datetime(u.t, unit="ms", utc=True).dt.floor("h")
        H[b, f.split("/")[-1][:-5]] = pd.DataFrame({"o": c.o, "v": c.v * c.c}).reindex(O.index).assign(f=u.r.groupby(level=0).sum()).assign(f=lambda x: x.f.fillna(0))
    return H
def trade(b, h, on, off=0., side=17e-4 / 2, look=72):
    """side = cost of one leg pair, one way, as a share of one leg's notional: 0.05% + 2bp Binance, 0.009-0.09% + 3bp there."""
    s = np.log(h.o / O[b]); g = (h.f.rolling(look, min_periods=look).mean() - F[b].rolling(look, min_periods=look).mean()) * 24; pos = np.zeros(len(s)); p = 0
    for i, (x, ok) in enumerate(zip(g.shift(1).to_numpy(), s.notna().to_numpy())):
        if not ok or np.isnan(x): p = 0
        elif p == 0: p = -1 if x > on else 1 if x < -on else 0
        elif x * p > -off: p = 0
        pos[i] = p
    pos = pd.Series(pos, s.index); r = pos * (s.shift(-1) - s).fillna(0) - pos.shift(1).fillna(0) * (h.f - F[b]) - pos.diff().abs().fillna(0) * side; return pos, r / 2, g
if __name__ == "__main__":
    H = load(); print(len(H), "matched")
    for (b, n), h in H.items():
        s = np.log(h.o / O[b]).dropna(); d = (h.f - F[b])[s.index]; print(f"{n:16s} days {len(s) // 24:4d} funding a year there {h.f[s.index].mean() * 876000:6.1f}% Binance {F[b][s.index].mean() * 876000:6.1f}% | gap swings (sd of 3-day mean, bps/day) {(d.rolling(72).mean() * 24e4).std():5.1f} | price gap sd {s.std() * 1e4:4.0f} bps")
    for on in (3e-4, 6e-4, 1e-3, 2e-3):
        for look in (24, 72):
            R = pd.DataFrame({k: trade(k[0], h, on, look=look)[1] for k, h in H.items()}); a = R.mean(axis=1).resample("D").sum(); a = a[a.ne(0).cumsum() > 0]; q = sum((trade(k[0], h, on, look=look)[0].diff().abs() > 0).sum() for k, h in H.items()) / 2; print(f"enter at {on * 1e4:.0f} bps/day look {look}h trades {q:.0f}", stat(a))
