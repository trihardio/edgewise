"""Shared panels, simulator and statistics for the Asia lab. Panels are day x stock float32 files in data/panel/<mkt>/, read as memmaps.
O H L C raw prices, R close-to-close return after splits and rights (no dividends), A traded value, M market cap (Korea only)."""
import pathlib, sys, csv, warnings, datetime as dt; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
B = pathlib.Path(__file__).parent; D = B / 'data'
class Panel:
    def __init__(s, mkt, y0=None, y1=None):
        s.mkt = mkt; p = D / 'panel' / mkt; s.dates = pd.DatetimeIndex(np.load(p / 'dates.npy')); s.codes = np.load(p / 'codes.npy', allow_pickle=False)
        a = 0 if y0 is None else s.dates.searchsorted(pd.Timestamp(f'{y0}-01-01')); b = len(s.dates) if y1 is None else s.dates.searchsorted(pd.Timestamp(f'{y1 + 1}-01-01'))
        s.dates = s.dates[a:b]; s.p, s.a, s.b = p, a, b; s.n = len(s.codes); s.names = pd.read_parquet(p / 'names.parquet'); s.brd = s.names.market.to_numpy(str)
    def __getattr__(s, k):
        if k.startswith('_') or len(k) > 2: raise AttributeError(k)
        x = np.load(s.p / f'{k}.npy', mmap_mode='r')[s.a:s.b]; s.__dict__[k] = x; return x
    def tk(s, px, i, d=None):
        if s.mkt == "vn" and s.brd[i] != "HSX": return .1  # HNX and UPCOM step, 100 dong
        return float(tick(s.mkt, px, d))
    def lims(s, d):
        """Vietnam: daily limit less a hair, by board; it widened in January 2013 (HNX, HOSE) and in July 2015 (UPCOM)"""
        a, b = d >= pd.Timestamp("2013-01-15"), d >= pd.Timestamp("2015-07-01"); return np.where(s.brd == "HSX", .066 if a else .046, np.where(s.brd == "HNX", .095 if a else .066, .145 if b else .095))
def tick(mkt, px, day=None):
    """one price step at a price"""
    px = np.asarray(px, dtype='float64')
    if mkt == 'kr':  # table before 2023 is coarser; the older one is used for every date before 25 Jan 2023
        new = day is not None and day >= pd.Timestamp('2023-01-25')
        return np.select([px < 1000, px < 2000, px < 5000, px < 10000, px < 20000, px < 50000, px < 100000, px < 200000, px < 500000],
                         [1, 1 if new else 5, 5, 10, 10 if new else 50, 50, 100, 100 if new else 500, 500], 1000)
    if mkt == 'jp':  # standard table; big names trade in finer steps
        return np.select([px <= 3000, px <= 5000, px <= 30000, px <= 50000, px <= 300000], [1, 5, 10, 50, 100], 1000)
    if mkt == 'tw': return np.select([px < 10, px < 50, px < 100, px < 500, px < 1000], [.01, .05, .1, .5, 1], 5)
    if mkt == "vn": return np.select([px < 10, px < 50], [.01, .05], .1)  # HOSE steps, thousand dong; HNX and UPCOM 0.1 (see Panel.tk)
    if mkt == "sg": return np.select([px < .2, px < 1], [.001, .005], .01)
    raise ValueError(mkt)
COMM = dict(kr=0.0010, jp=0.0008, tw=0.0010, vn=0.0025, sg=0.0012)  # a side; IBKR lists 0.08% for Japan and Taiwan, Korea not found so 0.10%
LIMIT = dict(kr=lambda d: 0.145 if d < pd.Timestamp('2015-06-15') else 0.295, tw=lambda d: 0.068 if d < pd.Timestamp('2015-06-01') else 0.098)
def sell_tax(mkt, d):
    if mkt in ("jp", "sg"): return 0.0
    if mkt == "vn": return 0.001
    if mkt == 'tw': return 0.003
    y = d.year
    return 0.003 if d < pd.Timestamp('2019-05-30') else 0.0025 if y < 2021 else 0.0023 if y < 2023 else {2023: .0020, 2024: .0018, 2025: .0015}.get(y, .0020)
def sim(P, plan, hold=None, slots=20, cost_x=1.0, acct=None, lot=1, w_fn=None, stop=None, cash_y=0.0, ticks=1.0, regime=None, open_fill=True, detail=False, cap=None):
    """plan: {signal day index: array of stock indices in order of preference}. Fill next open.
    hold=None: a rebalanced book, on each plan day sell what is not in the list and buy what is new (no resizing of keepers).
    hold=k: events, sell k sessions after the buy. slots: equal money, 1/slots of equity each. regime: bool per day, False = no new buys (and rebalanced books go flat)."""
    T = len(P.dates); O, H, L, C, R, A = P.O, P.H, P.L, P.C, P.R, P.A; m = P.mkt
    val, ent = {}, {}; cash = 1.0; eq = np.ones(T); trades = []; pend = set(); want = []; t0 = min(plan) if plan else 0; last = 1.0
    alive = P.__dict__.setdefault('lastday', np.where(np.isfinite(P.C).any(0), T - 1 - np.argmax(np.isfinite(np.asarray(P.C))[::-1], 0), -1))
    for t in range(t0 + 1, T):
        d = P.dates[t]; o, h, l, c, r = O[t], H[t], L[t], C[t], R[t]
        if t - 1 in plan:
            on = regime is None or regime[t - 1]; pk = list(plan[t - 1]) if on else []
            if hold is None: pend = {i for i in val if i not in set(pk)}; want = [i for i in pk if i not in val]
            else: want = [i for i in pk if i not in val]
        elif hold is not None: want = []
        if hold is not None: pend |= {i for i in val if t - ent[i][0] >= hold}
        cash *= 1 + cash_y / 250
        ov = {}
        for i in list(val):  # overnight
            if t > alive[i]:  # gone from the exchange: last price is what is left
                v = val.pop(i); e = ent.pop(i); cash += v * (1 - COMM[m] * cost_x); pend.discard(i); trades.append((e[0], t, i, v / e[1] - 1, 1)); continue
            if np.isfinite(r[i]):
                g = (1 + r[i]) * o[i] / c[i] if o[i] > 0 and c[i] > 0 else 1.0
                ov[i] = (1 + r[i]) / g; val[i] *= g
        lim0 = LIMIT[m](d) if m in LIMIT else None
        for i in list(pend):
            if i not in val: pend.discard(i); continue
            if not (o[i] > 0 and A[t, i] > 0): continue
            lim = P.lims(d)[i] if m == "vn" else lim0; gap = (1 + r[i]) * o[i] / c[i] - 1
            if h[i] == l[i] and (gap <= -lim if lim else gap < -0.10): continue  # locked limit down all day
            v = val.pop(i); e = ent.pop(i); pend.discard(i)
            net = v * (1 - (COMM[m] + sell_tax(m, d) + ticks * P.tk(o[i], i, d) / o[i]) * cost_x); cash += net; trades.append((e[0], t, i, net / e[1] - 1, 0))
        equity = cash + sum(val.values())
        for i in want:
            if len(val) >= slots or cash <= 1e-9: break
            if not (o[i] > 0 and A[t, i] > 0) or not np.isfinite(r[i]): continue
            lim = P.lims(d)[i] if m == "vn" else lim0; gap = (1 + r[i]) * o[i] / c[i] - 1
            if gap >= lim if lim else (h[i] == l[i] and gap > 0.10): continue  # limit up at the open: nobody sells
            z = min(equity / slots, cash)
            if cap is not None: z = min(z, equity * cap[t - 1, i])
            if acct: n = np.floor(z / equity * acct * equity / o[i] / lot); z = n * lot * o[i] / acct
            if z <= 0: continue
            cash -= z; val[i] = z * (1 - (COMM[m] + ticks * P.tk(o[i], i, d) / o[i]) * cost_x); ent[i] = (t, z)
        want = [i for i in want if i not in val] if hold is None else []
        for i in val:
            if i in ov and ent[i][0] != t: val[i] *= ov[i]
            elif ent[i][0] == t: val[i] *= c[i] / o[i]
        if stop is not None:
            for i in val:
                if val[i] / ent[i][1] - 1 <= -stop: pend.add(i)
        eq[t] = cash + sum(val.values())
    eq[:t0 + 1] = 1
    s = pd.Series(eq, P.dates).pct_change().fillna(0).iloc[t0 + 1:]
    return (s, pd.DataFrame(trades, columns=['ein', 'eout', 'i', 'ret', 'gone'])) if detail else s
def stats(s):
    s = s.dropna(); e = (1 + s).cumprod(); y = len(s) / 245
    return dict(cagr=round(100 * (e.iloc[-1] ** (1 / y) - 1), 1), sharpe=round(s.mean() / (s.std() + 1e-12) * 245 ** .5, 2), dd=round(100 * (1 - e / e.cummax()).max(), 1))
def years(s): return ' '.join(f'{y}:{100 * ((1 + g).prod() - 1):.0f}' for y, g in s.groupby(s.index.year))
def rolling(rets, first, key='sharpe', min_years=3):
    """rets: {name: daily returns}. Each year from `first`: pick the best name on earlier years only, trade it that year."""
    X = pd.DataFrame(rets).fillna(0); out, picks = [], {}
    for y in range(first, X.index[-1].year + 1):
        past = X[X.index.year < y]; 
        sc = past.mean() / past.std().replace(0, np.nan) if key == 'sharpe' else (1 + past).prod()
        k = sc.idxmax(); picks[y] = k; out.append(X.loc[X.index.year == y, k])
    return pd.concat(out), picks
def log(idea, n, note=''):
    f = B / 'trials.csv'; new = not f.exists()
    with open(f, 'a', newline='') as h:
        w = csv.writer(h); new and w.writerow(['when', 'idea', 'versions', 'note']); w.writerow([dt.datetime.now().isoformat(timespec='minutes'), idea, n, note])
def ranks(x, ok):
    """cross-section percentile 0..1 of x within ok, NaN outside (2-d, by row)"""
    x = np.where(ok & np.isfinite(x), x, np.nan); return pd.DataFrame(x).rank(axis=1, pct=True).to_numpy('float32')
