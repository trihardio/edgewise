"""Raw check of the shared panel: Binance 4h opens and funding, Gate daily ratios refetched today, for the coins that carry the result and four plain ones."""
import sys, json, time; sys.path.insert(0, "scripts/research/round21/review_more_venues"); sys.path.insert(0, "scripts/research/round20")
from v1_lean import *
from net import get
r20 = pd.read_csv(RS / "round20/review_insider_crypto/returns_big_money_lean_average_rebuilt.csv", parse_dates=[0]).set_index("date").iloc[:, 0]
q = np.load(H / "data/rf.npz"); w = np.load(H / "data/w.npz"); mine = pnl(w["BG"], q["r"], q["f"])[0]
print("my paper average vs r20 file, corr by lag", {d: round(mine["2025":].corr(r20.shift(d)), 3) for d in (-1, 0, 1)}, "by year", {y: round(mine[str(y)].corr(r20[str(y)]), 3) for y in (2024, 2025, 2026)})
def J(u):
    time.sleep(.3); return json.loads(get(u))
for c in ("LABUSDT", "PIPPINUSDT", "BEATUSDT", "RIVERUSDT", "ZECUSDT", "TIAUSDT", "BTCUSDT"):
    j = C.index(c); a = max(pd.Timestamp("2025-07-01"), grid[np.isfinite(O[:, j])][0]); k, f, g = [], [], []
    try:
        t = a
        while t < pd.Timestamp("2026-12-23"):
            x = J(f"https://fapi.binance.com/fapi/v1/klines?symbol={c}&interval=4h&limit=1500&startTime={int(t.timestamp()*1000)}")
            if not x: break
            k += x; t = pd.Timestamp(x[-1][0], unit="ms") + pd.Timedelta(hours=4)
        t = a
        while t < pd.Timestamp("2026-12-23"):
            x = J(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={c}&limit=1000&startTime={int(t.timestamp()*1000)}")
            if not x: break
            f += x; t = pd.Timestamp(x[-1]["fundingTime"], unit="ms") + pd.Timedelta(minutes=5)
        x = J(f"https://api.gateio.ws/api/v4/futures/usdt/contract_stats?contract={strip[c]}_USDT&interval=1d&limit=100&from={int(pd.Timestamp('2026-08-01').timestamp())}")
        g = pd.DataFrame(x); g.index = pd.to_datetime(g.time, unit="s")
    except Exception as e: print(c, "failed", repr(e)[:150]); 
    if k:
        o = pd.Series([float(x[1]) for x in k], pd.to_datetime([x[0] for x in k], unit="ms")).reindex(grid); m = np.isfinite(o) & np.isfinite(O[:, j]); e = (O[:, j][m] / o[m] - 1).abs()
        s = pd.Series([float(x["fundingRate"]) for x in f], (pd.to_datetime([x["fundingTime"] for x in f], unit="ms").round("min") - pd.Timedelta(minutes=1)).floor("4h")).groupby(level=0).sum().reindex(grid).fillna(0); u = (grid >= a) & (grid < s[s != 0].index[-1])
        print(c, "bars", int(m.sum()), "off by 0.1%", int((e > .001).sum()), "largest", round(float(e.max()), 5), "| funding sum raw", round(float(s[u].sum()), 4), "panel", round(float(F[u, j].sum()), 4), "cells off 1bp", int((np.abs(s[u] - F[u, j]) > 1e-4).sum()), end=" | ")
        if len(g): 
            for n, l in (("ttp", "top_lsr_size"), ("ls", "lsr_account")): v = pd.to_numeric(g[l]).reindex(days); m = v.notna() & np.isfinite(Z[f"G_{n}"][:, j]); print("gate", n, "days", int(m.sum()), "off 1%", int(((v[m] / Z[f"G_{n}"][m, j] - 1).abs() > .01).sum()), end=" ")
        print(flush=True)
