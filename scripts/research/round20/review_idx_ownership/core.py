"""Reviewer's signals and share-based book for Quarter Opener. Own code; the lab's files were closed when this was written."""
import os, pathlib, numpy as np, pandas as pd
D = pathlib.Path(__file__).resolve().parent / "data"
YAHOO = os.environ.get("WORLD") == "yahoo"                       # yahoo: 2009 to 2020-12, today's survivors only; day average guessed as (high+low+close)/3
P = pd.read_pickle(D / ("yahoo.pkl" if YAHOO else "panel.pkl")); K = pd.read_parquet(D / "ksei.parquet")
C0 = P["close"].where(P["close"] > 0); TR = (P["volume"] > 0) & (P["value"] > 0) & (P["high"] > 0) & (P["low"] > 0)
C = C0.ffill(); L = C.shift(1); F = (P["prev"].where(P["prev"] > 0) / L); F = F.where((F - 1).abs() > 1e-4, 1.).fillna(1.)  # split and rights factor: exchange reference price / last close
DPS = P["dps"].fillna(0.).clip(upper=C * .5)
RG = ((C + DPS) / (L * F) - 1).fillna(0.); RN = ((C + .9 * DPS) / (L * F) - 1).fillna(0.); TI = (1 + RG).cumprod().where(C.notna())  # gross for ranking, net of 10% tax for the book
V20 = P["value"].fillna(0).rolling(20, min_periods=20).median(); VW = P["value"] / P["volume"].where(P["volume"] > 0)
DAYS = C.index; YD = P["listed"].ffill()
def tick(p): return np.select([p < 200, p < 500, p < 2000, p < 5000], [1., 2., 5., 10.], 25.)
UPL = TR & (P["high"] == P["low"]) & (P["close"] > P["prev"]) & (P["offer_vol"].fillna(0) == 0)     # one price all day, no seller left
UPC = TR & (P["close"] == P["high"]) & (P["close"] > P["prev"]) & (P["offer_vol"].fillna(0) == 0)   # ended the day locked
DNL = TR & (P["high"] == P["low"]) & (P["close"] < P["prev"]) & (P["bid_vol"].fillna(0) == 0)
IB = K.pivot_table(index="asof", columns="code", values="Foreign IB", aggfunc="sum"); SEC = K.pivot_table(index="asof", columns="code", values="sec", aggfunc="max"); MADE = K.groupby("asof").made.first()
QS = [i for i in range(1, len(DAYS)) if DAYS[i].quarter != DAYS[i - 1].quarter]                      # first session of each quarter
rk = lambda s: s.rank(pct=True)

def mom(i, u, wins=(60, 120, 240)): return sum(rk((TI.iloc[i] / TI.iloc[i - w])[u]) for w in wins) / len(wins)
def held(i, u, tab=IB):                                         # latest file whose zip was stamped before the decision day's close
    a = [d for d in tab.index if MADE[d] < DAYS[i] + pd.Timedelta(hours=16)][-1]
    return tab.loc[a].reindex(u) / (SEC.loc[a].reindex(u) if YAHOO else YD.iloc[i][u])
def universe(i, floor=5e9): return C.columns[(TR.iloc[i] & (V20.iloc[i] >= floor)).values]
def score(i, kind="fib+mom", floor=5e9):
    u = universe(i, floor); ok = u[TI.iloc[i - 240][u].notna().values] if i >= 240 else u[:0]
    a = {"fib+mom": lambda: rk(held(i, u)) + mom(i, u), "val+mom": lambda: rk(V20.iloc[i][u]) + mom(i, u), "mom": lambda: mom(i, u), "fib": lambda: rk(held(i, u))}[kind]()
    return a.dropna().sort_values(ascending=False, kind="stable")

def run(entries, fill="vwap", hold=15, n=10, acct=1e8, cost=1., delay=0, subst=False, lock=UPL, tax=True, px=None):
    """entries: list of (decision row i, ranked codes). Buys on row i+1+delay, sells `hold` sessions later. Returns daily returns and the trade table."""
    out = pd.Series(0., index=DAYS); T = []; E = 1.
    px = VW if fill == "vwap" else px
    for i, codes in entries:
        b = i + 1 + delay; x = b + hold
        if b >= len(DAYS): continue
        val = {}; got = 0; cash = acct * E; pos = []
        for c in codes[:n * (3 if subst else 1)]:
            if got == n: break
            j = C.columns.get_loc(c)
            if not TR.iat[b, j] or lock.iat[b, j] or not px.iat[b, j] > 0: continue
            p = px.iat[b, j]; p = p + cost * tick(p); q = min(acct * E / n, .05 * V20.iat[i, j]) // (p * (1 + .0015 * cost) * 100) * 100
            if q <= 0: continue
            got += 1; e = x
            while e < len(DAYS) and (not TR.iat[e, j] or DNL.iat[e, j] or not px.iat[e, j] > 0): e += 1
            cash -= q * p * (1 + .0015 * cost); pos.append((c, j, q, p, e))
        last = min(max([z[4] for z in pos] or [x]), len(DAYS) - 1); path = np.full(last - b + 1, cash)
        for c, j, q, p, e in pos:
            end = min(e, len(DAYS) - 1); sh = q; div = 0.; got_out = None; v = []
            for t in range(b, end + 1):
                if t > b: sh /= F.iat[t, j]; div += sh * DPS.iat[t, j] * (.9 if tax else 1.)
                if t == e: s = px.iat[t, j]; got_out = sh * (s - cost * tick(s)) * (1 - .0025 * cost); v.append(got_out + div)
                else: v.append(sh * C.iat[t, j] + div)
            path[:len(v)] += v; path[len(v):] += v[-1]
            T.append(dict(code=c, dec=DAYS[i], buy=DAYS[b], sell=DAYS[end], pay=p, ret=v[-1] / (q * p * (1 + .0015 * cost)) - 1, w=q * p / (acct * E), pnl=(v[-1] - q * p * (1 + .0015 * cost)) / (acct * E)))
        eq = np.r_[acct * E, path]; out.iloc[b:last + 1] += eq[1:] / eq[:-1] - 1; E = path[-1] / acct
    return out, pd.DataFrame(T)

def stats(r, a="2021-01-01", z="2026-12-23"):
    r = r[a:z]; n = len(r) / 242; e = (1 + r).cumprod(); y = ((1 + r).groupby(r.index.year).prod() - 1) * 100
    return dict(cagr=round((e.iloc[-1] ** (1 / n) - 1) * 100, 1), sh=round(r.mean() / r.std() * 242 ** .5, 2), dd=round(-(e / np.maximum(e.cummax(), 1) - 1).min() * 100, 1), yrs=y.round(1).to_dict())
