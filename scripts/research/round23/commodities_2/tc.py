"""Round 19's Trend-carry book again, with commodities after 28 March 2024 on real fund prices instead of the rebuilt fronts. Same rules, same yearly weights, same costs."""
import sys, warnings; from pathlib import Path; warnings.filterwarnings("ignore")
H = Path(__file__).resolve().parent; RS = H.parents[1]; sys.path.insert(0, str(RS / "round19/macro"))
import numpy as np, pandas as pd, lib as L, roll, book
CUT = pd.Timestamp("2024-03-28"); r = pd.read_pickle(RS / "round22/picks_commodities/data/west3.pkl")[2]; m, p = L.load(ext=True); com = [c for c in r if c in m.index]; new = p["px"].index[p["px"].index > CUT]
def swap(carry, readd):
    q = {k: v.copy() for k, v in p.items()}
    for c in com:
        had = p["px"].loc[new, c].notna().any()
        if not had and not readd: continue
        base = p["px"][c][:CUT].dropna(); x = r[c].reindex(new); lim = x.last_valid_index()
        if lim is None: q["px"].loc[new, c] = np.nan; q["chg"].loc[new, c] = np.nan; continue
        x = x[:lim].fillna(0); px = base.iloc[-1] * (1 + x).cumprod(); q["px"].loc[px.index, c] = px; q["chg"].loc[px.index, c] = px.shift(1).fillna(base.iloc[-1]) * x
        if not carry: q["carry"].loc[new, c] = np.nan
    return q
def go(nm, q):
    b = L.Book(m, q); F = book.forecasts(b); Y, f, fb, h = book.main_book(b, F); w = b.weights(f.notna()); pos = roll.decorrelate(b, fb * w).ewm(span=5).mean(); y, y2 = roll.runpos(b, pos), roll.runpos(b, pos, k=2)
    k = L.lever(y); z, z2 = (y * k).dropna(), (y2 * k).dropna(); h_ = pos.shift(2).fillna(0); by = (h_ * b.z).mul(k, axis=0).T.groupby(b.cls).sum().T["2024-04":].mean() * 25200
    yr = (100 * ((1 + z["2022":]).groupby(z["2022":].index.year).prod() - 1)).round(1).to_dict(); s = z["2024-04":]; se = np.sqrt(252 / len(s))
    print(f"{nm:46s} to Mar 2024 {L.sr(z['2000':'2024-03-28']):.2f} | since Apr 2024 Sharpe {L.sr(s):5.2f} (one error {se:.2f}) 2x {L.sr(z2['2024-04':]):5.2f} {L.stat(s)} | {yr}"); print("     gain a year since Apr 2024 by class, before costs, %:", by.round(1).to_dict(), flush=True)
    g = (pos.shift(2).fillna(0).mul(k, axis=0) * (b.px.abs() / b.vol.shift(1))).abs().sum(axis=1); (z / g.reindex(z.index).clip(lower=1)).to_frame("one").assign(vol10=z, vol10_2x=z2, gross=g).to_parquet(H / f"data/tc_{nm.split()[0]}.parquet"); return z
print("commodities in the book", len(com), "of", len(m), "| with prices after March 2024 in round 19:", [c for c in com if p["px"].loc[new, c].notna().any()])
a = go("old as round 19 left it", p); b = go("fund fund prices, round 19's carry kept", swap(True, False)); c = go("fundnc fund prices, no carry after", swap(False, False)); d = go("fundall fund prices, dropped goods back in", swap(True, True))
x = pd.concat([a, b, d], axis=1)["2024-04":]; print("correlation with the old series since April 2024", x.corr().iloc[0].round(2).tolist())
# bonds: are the yield-made bond returns true to real funds?
e = pd.read_parquet(RS / "round19/macro/data/etf.parquet"); print("etf file", list(e.columns)[:30], e.index[-1])
