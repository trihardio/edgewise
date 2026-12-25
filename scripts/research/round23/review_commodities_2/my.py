"""Reviewer's rebuild of the small-contract Commodity Mix, written before the lab's code was opened.
Close of t: signal. Close of t+1: fill in whole contracts. Earns from t+2. P&L in dollars over the book."""
import sys, numpy as np, pandas as pd
from pathlib import Path
H = Path(__file__).resolve().parent; RS = H.parents[1]; M19 = RS / "round19/macro/data"; A = np.sqrt(252)
# units a contract, dollars a price unit, half spread in dollars, rolls a year when the front is held
K = dict(CRUDE_W=(100, 1, 1.0, 12), HEATOIL=(4200, 1, 4.2, 12), GASOILINE=(4200, 1, 4.2, 12), GAS_US=(1000, 1, 1.5, 12), GOLD=(1, 1, .5, 6), COPPER=(2500, 1, 1.25, 5),
         CORN=(500, .01, 2.5, 5), WHEAT=(500, .01, 2.5, 5), SOYBEAN=(500, .01, 2.5, 6), SOYMEAL=(10, 1, 1.5, 7), SOYOIL=(6000, .01, 1.8, 7))
N = list(K); COM = .85; CURVE = ("all carry", "group carry", "all front against next", "group front against next", "own carry", "own both")
UNIT = pd.Series({c: K[c][0] * K[c][1] for c in N}); SIDE = pd.Series({c: K[c][2] + COM for c in N}); ROLLS = pd.Series({c: K[c][3] for c in N})
def sh(y): return float(y.mean() / y.std() * A)
def scale(W, r, risk=.10, cap=1.):
    """Risk of what these weights earned over their last 60 days (weights known two closes earlier), multiplier at most 6, gross at most cap."""
    y = (W.shift(2) * r).sum(axis=1); v = (y.rolling(60, min_periods=30).std() * A).clip(lower=.01); q = W.mul((risk / v).clip(upper=6).fillna(0), axis=0); g = q.abs().sum(axis=1)
    return q.mul((cap / g.where(g > 0)).clip(upper=1).fillna(0), axis=0)
def families(which):
    if which == "lab": _, B, r, _ = pd.read_pickle(RS / "round22/picks_commodities/data/west3.pkl"); B = {g: b.astype(float) for g, b in B.items() if g not in CURVE}
    else: z = pd.read_pickle(RS / "round22/review_picks_commodities/data/w_mix_base.pkl"); B, r = z["B"], z["r"]
    return B, r.astype(float).fillna(0)
def mix(B, r):
    on = sum((b.abs().sum(axis=1).rolling(20, min_periods=1).max() > 0).astype(float) for b in B.values()); return scale(sum(B.values()).div(on.replace(0, np.nan), axis=0).fillna(0), r)
def size_const(r):
    x = pd.read_parquet(M19 / "x_front.parquet"); return pd.DataFrame({c: UNIT[c] * float(x[c].dropna().iloc[-1]) for c in N}, r.index)
def size_real(r):
    """Dollar size of one contract at that day's real price: held contract to March 2024, Yahoo front after."""
    x = pd.read_parquet(M19 / "x_front.parquet"); e, p = pd.read_parquet(M19 / "e_px.parquet"), pd.read_parquet(M19 / "p_px.parquet"); o = {}
    for c in N: a = (e[c] if c in e else p[c]).astype(float).abs(); a = pd.concat([a[:"2024-03-28"], x[c].dropna()["2024-03-29":]]); o[c] = a[~a.index.duplicated()].reindex(r.index).ffill().bfill() * UNIT[c]
    return pd.DataFrame(o)
def contracts(W, S, book, band=.6):
    T = (W * book / S).to_numpy(); n = np.zeros_like(T); h = np.zeros(T.shape[1])
    for i in range(len(T)): go = np.abs(T[i] - h) >= band; h = np.where(go, np.round(T[i]), h); n[i] = h
    return pd.DataFrame(n, W.index, W.columns)
def dollars(n, S, r, book, k=1., lag=2, start="2005"):
    h = n.shift(lag).fillna(0); g = h * S.shift(1) * r[N]; c = h.diff().abs().fillna(0) * SIDE * k + h.abs() * SIDE * 2 * ROLLS / 252 * k
    return ((g - c).sum(axis=1) / book)[start:], h, g / book
def st(y):
    e = (1 + y).cumprod(); by = y.groupby(y.index.year).apply(lambda g: (1 + g).prod() - 1); b = by.idxmax()
    return dict(cagr=round(100 * (e.iloc[-1] ** (252 / len(y)) - 1), 2), sr=round(sh(y), 2), vol=round(100 * y.std() * A, 1), dd=round(100 * (1 - e / e.cummax().clip(lower=1)).max(), 1), nobest=round(sh(y[y.index.year != b]), 2)), " ".join(f"{str(a)[2:]} {100 * v:.0f}" for a, v in by.items())
if __name__ == "__main__":
    L = pd.read_csv(H.parent / "commodities_2/returns_mix_small_contracts.csv", index_col=0, parse_dates=True).iloc[:, 0]; print("lab file", L.index[0].date(), L.index[-1].date(), len(L), *st(L)); keep = {}
    for who in ("lab", "mine"):
        B, r = families(who); X = mix(B, r); W = scale(X[N], r[N]); F = (W.shift(2) * r[N]).sum(axis=1); print("==", who, "weights; fractions, no cost", *st(F["2005":])); print("   1995-2004 fractions", st(F["1995":"2004"])[0])
        for nm, S in (("today's sizes", size_const(r)), ("real sizes", size_real(r))):
            n = contracts(W, S, 40000.); y, h, g = dollars(n, S, r, 40000.); y2 = dollars(n, S, r, 40000., 2.)[0]; keep[who, nm] = y
            print(nm, *st(y)); print("   2x", st(y2)[0], "| 10on", round(sh(y["2010":]), 2), "18on", round(sh(y["2018":]), 2), "22on", round(sh(y["2022":]), 2), "corr lab", round(y.corr(L), 3), "contracts/yr", round(float(h["2005":].diff().abs().sum().sum() / 22), 0), "gross", round(float((h.abs() * S / 40000).sum(axis=1)["2005":].mean()), 2), "max gross", round(float((h.abs() * S / 40000).sum(axis=1)["2005":].max()), 2))
            print("   1995-2004", st(dollars(n, S, r, 40000., start="1995")[0][:"2004"])[0]); print("   points", (100 * g["2005":].sum() / 22).round(2).to_dict())
    pd.to_pickle(keep, H / "data/my.pkl"); print("today's size", size_const(r).iloc[-1].round(0).to_dict())
