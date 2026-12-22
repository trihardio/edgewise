"""Buy the favourite: at a fixed time before the scheduled end, buy the side priced lo..hi and hold to the answer. Whole-account simulation with money locked until payout."""
import pandas as pd, numpy as np, sys
def rows(path="data/pm_rows.parquet", kind="other", H=14):
    r = pd.read_parquet(path); r = r[(r.H == H) & (r.sport == (kind == "sport")) if kind != "all" else (r.H == H)].copy()
    yes = r.p0 >= .5; r["seen"] = np.where(yes, r.p0, 1 - r.p0); r["fill"] = np.where(yes, r.p1, 1 - r.p1); r["hit"] = np.where(yes, r.win, 1 - r.win); r["side"] = np.where(yes, "yes", "no")
    r["t_in"] = pd.to_datetime(r.tfill, unit="s", utc=True); r["t_out"] = r[["closed", "end"]].max(axis=1).where(r.closed.notna(), r.end); r["t_out"] = r.closed.where(r.closed.notna(), r.end).clip(lower=r.t_in + pd.Timedelta(hours=1))
    return r
def roi(r, half=.005, rate=.05):
    p = (r.fill + half).clip(upper=.999); fee = rate * p * (1 - p); return (r.hit - p - fee) / (p + fee)
def pick(r, lo, hi, per_event=1):
    x = r[(r.seen >= lo) & (r.seen < hi) & (r.fill < .985) & (r.fill > .05)].copy(); x["k"] = pd.util.hash_pandas_object(x.id, index=False)      # one bet an event, drawn blind
    return x.sort_values("k").groupby("ev").head(per_event).sort_values("t_in")
def account(x, ret, stake=.02, cap=1.0):
    """Stake a fixed share of equity per event while free money lasts. Marked at cost until payout, so drawdown shows at payout."""
    import heapq
    eq, busy, h, out = 1., 0., [], []
    for t, te, r in zip(x.t_in, x.t_out, ret):
        while h and h[0][0] <= t: q, s, pnl = heapq.heappop(h); busy -= s; eq += pnl; out.append((q, eq))
        s = stake * eq
        if busy + s <= cap * eq: heapq.heappush(h, (te, s, s * r)); busy += s
    while h: q, s, pnl = heapq.heappop(h); eq += pnl; out.append((q, eq))
    return pd.Series([e for _, e in out], pd.DatetimeIndex([q for q, _ in out])).resample("D").last().ffill()
def line(x, r):
    g = r.groupby(x.y); return f"n{len(x):5d} hit {x.hit.mean():.3f} paid {x.fill.mean():.3f} roi {r.mean() * 100:5.2f}% t {r.mean() / r.std() * len(r) ** .5:5.2f} | " + " ".join(f"{y}:{v.mean() * 100:.1f}({len(v)})" for y, v in g)
if __name__ == "__main__":
    for kind in ("other", "sport"):
        for H in (60, 30, 14, 7, 3, 1):
            r = rows(kind=kind, H=H); r["y"] = r.t_in.dt.year
            for lo, hi in ((.6, .8), (.8, .9), (.9, .95), (.95, .98)):
                x = pick(r, lo, hi)
                if len(x) > 60: print(kind, f"{H:2d}d {lo:.2f}-{hi:.2f}", line(x, roi(x)))
