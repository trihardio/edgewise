"""Simplified, tradeable versions of the regime book on real-trade prices. Every line printed is one version (logged to trials_simple.txt)."""
from book import *
SG = pickle.load(open(H / "data/signals.pkl", "rb"))
def bk(wf, T, s, h=False, hold=None, cm=1.0, coins=("BTC", "ETH"), eng="T"):
    """wf(D) -> weight per Friday (0..1)."""
    tot = 0
    for c in coins:
        D = SG[c]; w = wf(D).to_numpy(float); w = np.where(np.isfinite(w), w, 0); r = np.zeros(len(D))
        for i in np.where((D.index.dayofweek == 4) & (w != 0))[0]:
            L = STR[s] if s != "CP" else (STR["C50"] if D.up.iloc[i] >= 2 else STR["P50"]); r = r + series(c, [i], T, L, h, eng, hold=hold, hm=cm, fm=cm)[0].to_numpy() * w[i]
        tot = tot + r / len(coins)
    return pd.Series(tot, D.index)["2019-07":"2026-12-21"]
def show(nm, r, log=True):
    s = f"{nm:34s}" + " ".join(f"{k}={v}" for k, v in st(r).items()) + " | " + yr(r); print(s)
    if log: open(H / "data/trials_simple.txt", "a").write(s + "\n")
    return r
P = lambda D: (D.p365.fillna(D.p180) + D.p180) / 2
if __name__ == "__main__":
    for q in (.3, .4, .5, .6, 1.01): show(f"LO STD28 p<{q}", bk(lambda D: (P(D) < q) * 1., 28, "STD"))
    for T in (7, 14, 21, 42): show(f"LO STD{T} p<.5", bk(lambda D: (P(D) < .5) * 1., T, "STD"))
    show("LO STD28 hold14", bk(lambda D: (P(D) < .5) * 1., 28, "STD", hold=14)); show("LO STG25 28", bk(lambda D: (P(D) < .5) * 1., 28, "STG25"))
    show("LO STD28 hedged", bk(lambda D: (P(D) < .5) * 1., 28, "STD", True)); show("HI STD28 p>=.5 (wrong side)", bk(lambda D: (P(D) >= .5) * 1., 28, "STD"))
    a = show("LO STD28 ramp", bk(lambda D: (2 * (.75 - P(D))).clip(0, 1), 28, "STD"))
    for s, T in (("-P25", 14), ("-PS", 14), ("-STD", 7), ("-STDh", 7)):
        z = HI.get(s); b = show(f"HI {s}{T} ramp", bk(lambda D: (2 * (P(D) - .25)).clip(0, 1), T, z[0], bool(z[1]))); show(f"LO ramp + HI {s}{T} ramp", a + b)
