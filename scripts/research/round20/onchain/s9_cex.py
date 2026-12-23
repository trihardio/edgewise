"""Coins held by exchanges (DefiLlama wallets, November 2022 on): per coin flow in or out as a picker, and total coin and stablecoin balances as timing.
A value dated d is read at 00:00 UTC of d; it trades at 00:00 of d+1. A one-day change over 25% of a balance is a wallet added or moved, not a flow: set to zero."""
import glob, os, numpy as np, pandas as pd, warnings; warnings.filterwarnings("ignore")
from lib import D, st, yr, log, ex_best
from coins import spot, rets, L, T
import pyarrow.parquet as pq
have = set(pq.ParquetFile(T / "spotx_close.parquet").schema_arrow.names); MAP = {"WETH": "ETH", "WBTC": "BTC", "TRON": "TRX", "WBNB": "BNB", "STETH": None, "USDT0": "USDT", "WAVAX": "AVAX", "WSOL": "SOL"}
bad = {"USDT", "USDC", "BUSD", "TUSD", "FDUSD", "DAI", "USDP", "USD1", "RLUSD", "PYUSD", "USDE", "PAXG", "XAUT", "EUR", "WBETH", "BETH", "UST", "USTC"}; Q, V = {}, {}
for p in sorted(glob.glob(str(D / "cex/*.parquet"))):
    s = os.path.basename(p)[:-8]; d = pd.read_parquet(p); d["sym"] = d.sym.astype(str).str.upper().map(lambda x: MAP.get(x, x)); d = d[d.sym.notna()]; d["day"] = d.day.dt.normalize(); keep = d.groupby("sym").usd.max(); d = d[d.sym.isin(keep[keep > 1e6].index)]
    q = d.groupby(["day", "sym"]).qty.sum().unstack().astype("float64"); v = d.groupby(["day", "sym"]).usd.sum().unstack().astype("float64"); i = pd.date_range(q.index[0], q.index[-1]); Q[s] = q.reindex(i).ffill(limit=3); V[s] = v.reindex(i).ffill(limit=3)
    ch = q.pct_change(fill_method=None).abs(); print(f"{s:14s} {q.index[0].date()} {q.index[-1].date()} coins {q.shape[1]:4d} days {len(q)} missing {len(i) - len(q)}, jumps >25% by year", ((ch > .25) & (v > 1e6)).sum(axis=1).groupby(ch.index.year).sum().to_dict(), "usd now $%.1fB" % (v.iloc[-2].sum() / 1e9))
idx = pd.date_range("2022-11-15", "2026-12-22"); syms = sorted({c for q in Q.values() for c in q} | {"BTC"}); U = [s + "USDT" for s in syms if s + "USDT" in have and s not in bad]; o, c, qv = spot(U); o, c, qv = (x.reindex(idx) for x in (o, c, qv)); r = rets(o, c)
flow, bal, pos, ex_n = (pd.DataFrame(0., idx, U) for _ in range(4)); cash = pd.Series(0., idx); cashf = pd.Series(0., idx); jump = pd.DataFrame(0., idx, U)
for s, q in Q.items():
    for k in [x for x in ("USDT", "USDC", "BUSD", "FDUSD", "TUSD", "DAI") if x in q]:
        x = q[k].reindex(idx); g = x.pct_change(fill_method=None); cash += x.fillna(0); cashf += (x.diff().where(g.abs() < .25, 0)).fillna(0)
    a = [x for x in q if x + "USDT" in U]; x = q[a].reindex(idx).set_axis([z + "USDT" for z in a], axis=1); g = x.pct_change(fill_method=None); dx = x.diff().where(g.abs() < .25, 0); big = (V[s][a].reindex(idx).set_axis(x.columns, axis=1) > 3e5)
    dx = dx.where(big, 0); flow[x.columns] += dx.fillna(0); bal[x.columns] += x.where(big).fillna(0); pos[x.columns] += np.sign(dx).fillna(0); ex_n[x.columns] += big * 1.; jump[x.columns] += ((g.abs() >= .25) & big) * 1.
usd = bal * c.shift(1); liq = qv.rolling(30, min_periods=20).median().shift(1); live = (liq > 1e6) & r.notna() & (usd > 1e6) & (c.rolling(60).count().shift(1) >= 55); print("coins", len(U), "live a day", live.sum(axis=1).groupby(live.index.year).mean().round(0).to_dict(), "jump rows", jump.where(live).sum(axis=1).groupby(idx.year).sum().to_dict())
S = {}
for n in (1, 3, 7, 14, 30, 60):
    f = flow.rolling(n).sum(); S[f"share{n}"] = f / bal.rolling(n).mean().replace(0, np.nan); S[f"vol{n}"] = f * c.shift(1) / (liq * n)
    if n in (7, 30): S[f"agree{n}"] = np.sign(pos).rolling(n).sum() + f.rank(axis=1, pct=True) * .01
S["share7_x30"] = S["share7"] - S["share30"] * 7 / 30; S["bal_x90"] = L(bal.where(bal > 0) / bal.where(bal > 0).rolling(90, min_periods=60).mean()); S["bal_to_vol"] = L(usd.where(usd > 0) / liq)
ret7 = L(c).diff(7).shift(1)
def resid(s): a, b = s.rank(axis=1, pct=True).where(live), ret7.rank(axis=1, pct=True).where(live); am, bm = a.sub(a.mean(axis=1), axis=0), b.sub(b.mean(axis=1), axis=0); return am.sub(bm.mul((am * bm).mean(axis=1) / (bm ** 2).mean(axis=1), axis=0))
S["share7_beyond_px"] = resid(S["share7"]); S["share30_beyond_px"] = resid(S["share30"]); S["px7 (control)"] = ret7
def book(s, hold, frac, lag=1, cost=.0020):
    s = s.replace([np.inf, -np.inf], np.nan).shift(lag).where(live); k = s.rank(axis=1, pct=True); n = s.notna().sum(axis=1); hi, lo = (k > 1 - frac) * 1., (k <= frac) * 1.; w = hi.div(hi.sum(axis=1), axis=0).fillna(0); v = lo.div(lo.sum(axis=1), axis=0).fillna(0); w[n < 15] = 0; v[n < 15] = 0
    w, v = w.rolling(hold).mean().fillna(0), v.rolling(hold).mean().fillna(0); return (w * r.fillna(0)).sum(axis=1) - cost * w.diff().abs().sum(axis=1), -(v * r.fillna(0)).sum(axis=1) - cost * v.diff().abs().sum(axis=1)
ew = live.div(live.sum(axis=1), axis=0).fillna(0); ew = (ew * r.fillna(0)).sum(axis=1)["2023-01-20":]; print("equal weight", st(ew), yr(ew)); rows = []
for k, s in S.items():
    for hold in (3, 7, 21):
        for fr in (.2, .33): A, B = book(-s if "control" not in k else s, hold, fr); z = ((A + B) / 2)["2023-01-20":]; h = z.index[len(z) // 2]; rows.append(dict(name=f"{k}_h{hold}_{fr}", **st(z), h1=st(z[:h])["sh"], h2=st(z[h:])["sh"], long=st((A - ew).dropna())["sh"], short=st((B + ew).dropna())["sh"], note=yr(z)))
t = pd.DataFrame(rows); log("exchange balance picks (long = coins leaving)", rows); print(len(t), "median", t.sh.median()); print(t.groupby(t.name.str.replace(r"_h\d+_.*", "", regex=True)).agg(sh=("sh", "median"), h1=("h1", "median"), h2=("h2", "median"), long=("long", "median"), short=("short", "median"), best=("sh", "max")).round(2).sort_values("sh").to_string()); b = t.sort_values("sh"); print(b.iloc[[0, -2, -1]][["name", "cagr", "sh", "dd", "h1", "h2", "note"]].to_string(index=False, header=False))
btc, eth = c["BTCUSDT"], c["ETHUSDT"]; TS = {}
for n in (3, 7, 14, 30, 60): TS[f"btc_out{n}"] = -flow["BTCUSDT"].rolling(n).sum() / bal["BTCUSDT"]; TS[f"eth_out{n}"] = -flow["ETHUSDT"].rolling(n).sum() / bal["ETHUSDT"]; TS[f"cash_in{n}"] = cashf.rolling(n).sum() / cash; TS[f"alts_out{n}"] = -(flow * c.shift(1)).drop(columns=["BTCUSDT", "ETHUSDT"]).sum(axis=1).rolling(n).sum() / usd.drop(columns=["BTCUSDT", "ETHUSDT"]).sum(axis=1)
rows = []
for a, y in (("btc", r["BTCUSDT"]), ("eth", r["ETHUSDT"]), ("alts", ew)):
    y = y["2023-01-20":]
    for k, s in TS.items():
        for kind, m in (("sign", s), ("z", s - s.rolling(180, min_periods=60).median())):
            x = m.shift(1).reindex(y.index); on, off = y[x > 0], y[x <= 0]
            if len(on) > 100 and len(off) > 100: h = y.index[len(y) // 2]; rows.append((f"{a} {k} {kind}", round((on.mean() - off.mean()) / np.sqrt(on.var() / len(on) + off.var() / len(off)), 1), round((on[:h].mean() - off[:h].mean()) * 36500), round((on[h:].mean() - off[h:].mean()) * 36500)))
t = pd.DataFrame(rows, columns=["name", "t", "h1", "h2"]); log("exchange balance timing", [dict(name=x.name_, note=f"t {x.t}") for x in t.rename(columns={"name": "name_"}).itertuples()]); print(len(t), "share |t|>2", round((t.t.abs() > 2).mean(), 2)); print(t.reindex(t.t.abs().sort_values(ascending=False).index).head(10).to_string(index=False, header=False))
