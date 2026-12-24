"""Real SPY option quotes (DoltHub, end of day, 2019-26). Every Wednesday enter each structure at the quoted bid and ask, hold to expiry, settle on the SPY close.
Result per trade in % of spot, plain and with a daily delta hedge. State of the two keys is read at the close of the day BEFORE the quote."""
import glob, sys
from panel import *
Y = pd.read_parquet(H.parents[1] / "round19/options/data/yahoo.parquet", columns=["Date", "Adj Close", "Close", "t"]); Y = Y[Y.t == "SPY"].set_index("Date"); PX = Y.Close.loc["2018":]; DIV = (PX.shift(1) * Y["Adj Close"].loc["2018":].pct_change() - PX.diff()).fillna(0)
RF = pd.read_parquet(H / "data/panel.parquet", columns=["rf"]).rf   # a hedge in shares is financed at bills
FEE = .0065                                   # dollars a share: 0.65 a contract
TEN = {"2w": (8, 18), "4w": (20, 38), "8w": (42, 70)}
STR = {"straddle": (("P", .5, -1), ("C", .5, -1)), "strangle25": (("P", .25, -1), ("C", .25, -1)), "put50": (("P", .5, -1),), "put25": (("P", .25, -1),), "put10": (("P", .1, -1),), "call25": (("C", .25, -1),),
       "putspread": (("P", .3, -1), ("P", .1, 1)), "condor": (("P", .3, -1), ("P", .1, 1), ("C", .3, -1), ("C", .1, 1)), "ironfly": (("P", .5, -1), ("P", .1, 1), ("C", .5, -1), ("C", .1, 1))}
def chain(name="spyw", sym="SPY"):
    d = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(str(H / f"data/{name}/*.parquet")))]); d = d[d.act_symbol == sym]
    d["date"] = pd.to_datetime(d.date); d["expiration"] = pd.to_datetime(d.expiration)
    for c in ("strike", "bid", "ask", "vol", "delta"): d[c] = pd.to_numeric(d[c])
    return d.drop_duplicates(["date", "expiration", "strike", "call_put"])
def bs(S, K, T, v, cp):
    T = np.maximum(T, 1e-6); s = v * np.sqrt(T); d1 = np.log(S / K) / s + s / 2; c = S * norm.cdf(d1) - K * norm.cdf(d1 - s); dl = norm.cdf(d1)
    return (c, dl) if cp == "C" else (c - S + K, dl - 1)
def trades(d, px, div, side=1, days=None, hc=.0005):
    """side 1 sells the structure, -1 buys it. Daily path of each trade is returned too (model mark between entry and expiry, real quote at entry, real settlement)."""
    out, path = [], []; vix = pd.read_parquet(H / "data/panel.parquet", columns=["VIX"]).VIX.ffill(); cal = px.index
    for (t, e), g in d.groupby(["date", "expiration"]):
        if days is not None and t not in days or t not in cal: continue
        ten = next((k for k, (a, b) in TEN.items() if a <= (e - t).days <= b), None)
        if ten is None or e > cal[-1]: continue
        i, j = cal.get_loc(t), cal.searchsorted(e, "right") - 1; S = px.iloc[i:j + 1].to_numpy(float); D = div.iloc[i:j + 1].to_numpy(float) - S * RF.reindex(cal[i:j + 1]).ffill().fillna(0).to_numpy(); T = np.maximum((e - cal[i:j + 1]).days, 0) / 365; vs = (vix.reindex(cal[i:j + 1]).ffill() / vix.asof(t)).to_numpy() ** .8
        for s, legs in STR.items():
            cash = 0; mid = 0; val = np.zeros(len(S)); dlt = np.zeros(len(S)); ok = True
            for cp, dd, q in legs:
                h = g[(g.call_put.str[0] == cp) & (g.bid > 0) & (g.ask >= g.bid)]
                if len(h) < 4: ok = False; break
                r = h.iloc[(h.delta.abs() - dd).abs().argmin()]
                if abs(abs(r.delta) - dd) > .3 * dd + .03: ok = False; break
                q = q * side; cash += -q * (r.bid if q < 0 else r.ask) - FEE; mid += -q * (r.bid + r.ask) / 2; p, dl = bs(S, r.strike, T, max(r.vol, .03) * vs, cp); pay = max(0, (S[-1] - r.strike) * (1 if cp == "C" else -1)); p[-1] = pay; p[0] = (r.bid + r.ask) / 2; val += q * p; dl[-1] = 0; dlt += q * dl
            if not ok: continue
            m = cash + val; hp = np.r_[0, np.cumsum(-dlt[:-1] * (np.diff(S) + D[1:]) - np.abs(np.diff(-dlt, prepend=0)[:-1]) * S[:-1] * hc)]
            hp[-1] -= abs(dlt[-2]) * S[-1] * hc if len(dlt) > 1 else 0
            out.append((t, e, ten, s, S[0], mid / S[0] * 100, cash / S[0] * 100, m[-1] / S[0] * 100, (m[-1] + hp[-1]) / S[0] * 100)); path.append((cal[i:j + 1], np.diff(m, prepend=0) / S[0], np.diff(m + hp, prepend=0) / S[0]))
    return pd.DataFrame(out, columns="t e ten s spot mid credit plain hedged".split()), path
def states(P):
    kv, kc = pct(P.VIX), pct(P.RC21); term = P.VIX / P.VIX3M
    return pd.DataFrame({"kv": kv, "kc": kc, "k1": pct(P.COR1M), "k3": pct(P.COR3M), "term": term}).shift(1)
if __name__ == "__main__":
    d = chain(); P = pd.read_parquet(H / "data/panel.parquet"); Z = states(P).ffill(limit=60)
    ok = d[(d.bid > 0)]; atm = ok[(ok.delta.abs() > .4)]; print("days by year", d.groupby(d.date.dt.year).date.nunique().to_dict()); print("half spread % of mid, ATM", (((atm.ask - atm.bid) / (atm.ask + atm.bid)) * 100).groupby(atm.date.dt.year).median().round(2).to_dict())
    T, path = trades(d, PX, DIV); T.to_parquet(H / "data/spy_trades.parquet"); T = T.join(Z, on="t"); print("trades", len(T), T.groupby("ten").t.nunique().to_dict())
    T["st"] = np.where(T.kv > .5, "V+", "V-"); T["st"] = T.st + np.where(T.kc > .5, "C+", "C-"); f = lambda c: T.groupby(["ten", "s", "st"])[c].mean().unstack().round(3)
    print(T.drop_duplicates("t").st.value_counts().to_dict()); print("hedged, % of spot a trade"); print(f("hedged").to_string()); print("plain"); print(f("plain").to_string()); print("by year, 4w straddle hedged"); print(T[(T.s == "straddle") & (T.ten == "4w")].groupby([T.t.dt.year, "st"]).hedged.agg(["mean", "size"]).unstack().round(2).to_string())
