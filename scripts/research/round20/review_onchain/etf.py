"""My rebuild of the ETF-flow rule from its description, on a 4-hour grid of real perp opens."""
import json
from pathlib import Path
import numpy as np, pandas as pd
H = Path(__file__).resolve().parent; R = H.parents[3]; L = R / "scripts/research/round20/onchain/data"
END = pd.Timestamp("2026-12-23 04:00")

def prices():
    """open at each 4 h mark, funding paid at each mark (by whoever holds just before it)"""
    x = pd.read_parquet(H / "data/hourly.parquet"); o = {}; f = {}
    for s, k in (("BTC", "btc"), ("ETH", "eth"), ("SOL", "sol")):
        a = x[f"{s}USDT_open"].dropna(); a = a[a.index.hour % 4 == 0]
        j = json.loads((H / f"data/k4_{s}.json").read_text()); b = pd.Series([float(v[1]) for v in j], pd.to_datetime([v[0] for v in j], unit="ms").as_unit("ns"))
        ov = a.index.intersection(b.index); print(s, "archive to", a.index[-1], "| live from", b.index[0], "| overlap", len(ov), "worst gap", float((a[ov] / b[ov] - 1).abs().max()))
        o[s] = pd.concat([a, b[b.index > a.index[-1]]])
        y = [pd.read_parquet(R / f"data/cache/binance_vision/{d}/{s}USDT.parquet")["rate"] for d in ("funding", "funding_archive") if (R / f"data/cache/binance_vision/{d}/{s}USDT.parquet").exists()]
        y = pd.concat(y); y.index = y.index.tz_convert(None).as_unit("ns").round("h"); j = json.loads((H / f"data/f_{s}.json").read_text())
        z = pd.Series([float(v["fundingRate"]) for v in j], pd.to_datetime([v["fundingTime"] for v in j], unit="ms").as_unit("ns").round("h"))
        y = pd.concat([y, z]); f[s] = y[~y.index.duplicated()].sort_index()
    G = pd.date_range("2024-01-11", END, freq="4h"); O = pd.DataFrame(o).reindex(G); F = pd.DataFrame({k: v.groupby(v.index.ceil("4h")).sum() for k, v in f.items()}).reindex(G)
    print("missing opens", int(O.isna().sum().sum()), "| funding marks a day", round(float(F["BTC"].notna().sum() / (len(G) / 6)), 2), "| last funding", F["BTC"].last_valid_index())
    return O.ffill(), F.fillna(0)

def flows():
    j = json.loads((L / "etf_flows_20261223_0354utc.json").read_text())
    return pd.Series({pd.Timestamp(r["day"][:10]): r["total_flow_usd"] / 1e6 for r in j if r["gecko_id"] == "bitcoin"}).sort_index()

def signals(x):
    pr = lambda n: x.rolling(n).apply(lambda a: (a[-1] > a[:-1]).mean(), raw=True)   # share of the earlier days in the window that were lower
    m = lambda n: x.shift(1).rolling(n).mean()
    s = pd.DataFrame({"pos": np.sign(x), "m5": np.sign(x - m(5)), "m20": np.sign(x - m(20)), "p60": np.sign(pr(60) - .5), "p120": np.sign(pr(120) - .5)}).where(lambda d: d.notna(), 0)
    s["vote"] = s.mean(axis=1); return s

def pos_line(sig, G, hh, hold, delay=0):
    """position on each 4 h bar. Entry hh:00 of d+1 (+delay days)."""
    p = np.zeros(len(G)); e = [d + pd.Timedelta(days=1 + delay, hours=hh) for d in sig.index]
    for k, (t, v) in enumerate(zip(e, sig.to_numpy())):
        lim = t + pd.Timedelta(hours={"16": 16, "24": 24, "next": 72}[hold])
        if hold == "next" and k + 1 < len(e): lim = min(lim, e[k + 1])
        a, b = G.searchsorted(t), G.searchsorted(lim); p[a:b] = v
    return p

BOOK = {"BTC": (1, 0, 0), "ETH": (0, 1, 0), "SOL": (0, 0, 1), "third": (1 / 3, 1 / 3, 1 / 3)}
MODE = {"ls": lambda p: p, "long": lambda p: np.clip(p, 0, 1), "short": lambda p: np.clip(p, -1, 0)}
SIG, HOLD = ("pos", "m5", "m20", "p60", "p120", "vote"), ("16", "24", "next")

class Px:
    def __init__(s):
        O, F = prices(); s.G = O.index; o = O.to_numpy(); s.r = np.zeros_like(o); s.r[:-1] = o[1:] / o[:-1] - 1
        f = F.to_numpy(); s.f = np.zeros_like(f); s.f[:-1] = f[1:]          # funding at the mark that ends the bar
        s.day = s.G.normalize(); s.O = O
    def run(s, W, cost=.0007):
        """W: bars x 3 weights. Net return by day."""
        t = np.abs(np.diff(np.vstack([np.zeros((1, 3)), W]), axis=0)).sum(1)
        n = (W * (s.r - s.f)).sum(1) - cost * t
        return pd.Series(n, s.G).groupby(s.day).apply(lambda v: (1 + v).prod() - 1), t.sum() / (len(s.G) / 6)

def st(x, a=None, b="2026-12-22"):
    x = x.loc[a:b]; e = (1 + x).cumprod(); y = len(x) / 365
    return dict(cagr=round(100 * (e.iloc[-1] ** (1 / y) - 1), 1), sh=round(x.mean() / x.std() * 365 ** .5, 2), dd=round(100 * (1 - e / e.cummax().clip(lower=1)).max(), 1),
                yrs=" ".join(f"{k}:{100 * ((1 + v).prod() - 1):+.1f}" for k, v in x.groupby(x.index.year)))

def grid(px, sig, hours=(4, 8, 12), delay=0):
    P = {(g, h, k): pos_line(sig[g], px.G, h, k, delay) for g in SIG for h in hours for k in HOLD}
    return {(g, h, k, m, b): np.outer(MODE[m](p), BOOK[b]) for (g, h, k), p in P.items() for m in MODE for b in BOOK}

def chain(px, V, cost=.0007, top=10, a="2024-01-12"):
    keys = list(V); M = np.stack([px.run(V[k], cost)[0].to_numpy() for k in keys]); days = px.G.normalize().unique(); W = np.zeros((len(px.G), 3)); picks = {}
    cuts = [pd.Timestamp(c) for c in ("2025-01-01", "2025-07-01", "2026-01-01", "2026-07-01", "2027-01-01")]; i0 = days.searchsorted(pd.Timestamp(a))
    for c0, c1 in zip(cuts, cuts[1:]):
        x = M[:, i0:days.searchsorted(c0)]; sh = x.mean(1) / x.std(1); best = [keys[k] for k in np.argsort(-sh)[:top]]; picks[str(c0.date())] = best
        k = (px.G >= c0) & (px.G < c1); W[k] = np.mean([V[b][k] for b in best], 0)
    return px.run(W, cost)[0], W, picks, M

if __name__ == "__main__":
    px = Px(); x = flows(); print("flow days", len(x), x.index[0].date(), x.index[-1].date(), "zeros", int((x == 0).sum()), "gaps > 4 d", [str(d.date()) for d in x.index[1:][np.diff(x.index) > np.timedelta64(4, "D")]])
    sig = signals(x); V = grid(px, sig); print("versions", len(V))
    n, W, picks, M = chain(px, V); print("CHAIN", st(n, "2025-01-01")); n2 = chain(px, V, .0014)[0]; print("CHAIN 2x cost", st(n2, "2025-01-01"))
    for k, v in picks.items(): print(k, pd.Series(["/".join(map(str, b)) for b in v]).to_list()[:10])
    n.loc["2025-01-01":].rename_axis("date").rename("ret").to_csv(H / "data/my_etf_chain.csv")
    A = np.mean(list(V.values()), 0); a1, tn = px.run(A); print("ALL 648", st(a1, "2024-01-12"), "turnover/day", round(tn, 2), "| 2x", st(px.run(A, .0014)[0], "2024-01-12")["cagr"])
    a1.loc["2024-01-12":].rename_axis("date").rename("ret").to_csv(H / "data/my_etf_all.csv")
    S = V["vote", 8, "next", "ls", "third"]; s1, tn = px.run(S); print("SIMPLE", st(s1, "2024-01-12"), "turnover/day", round(tn, 2), "| 2x", st(px.run(S, .0014)[0], "2024-01-12")["cagr"])
    s1.loc["2024-01-12":].rename_axis("date").rename("ret").to_csv(H / "data/my_etf_simple.csv")
    print("exposure all/simple", round(A.sum(1).mean(), 3), round(S.sum(1).mean(), 3)); b = np.zeros_like(S); b[:, 0] = 1; print("BTC hold", st(px.run(b)[0], "2024-01-12"))
    np.savez_compressed(H / "data/my_etf.npz", M=M.astype("float32"), keys=["/".join(map(str, k)) for k in V])
