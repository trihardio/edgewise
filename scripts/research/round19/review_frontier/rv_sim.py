"""Reviewer's own rule and account for the Buy-NO book, from the written description only."""
import pandas as pd, numpy as np, functools
@functools.lru_cache
def panel():
    r = pd.read_parquet("data/rv_panel.parquet"); r = r[r.outs == '["Yes", "No"]'].copy(); r["big"] = r.p_tr.isna() & (r.vol > 3e5)
    r["listed"] = (r.end - r.start) / 86400; r["cnt"] = r.groupby("ev").id.transform("nunique"); return r[r.listed >= 7]
def signals(lo, hi, h0=10, h1=45, usd=5000, kind="all", bigp="px_le", big="keep", cost=(.058, .036, .023), extra=0., rate=.05):
    r = panel(); p = np.where(r.big, r[bigp], r.p_tr); r = r.assign(p=p)
    ok = r.p.between(lo, hi) & r.H.between(h0, h1) & np.where(r.big, big == "keep", (r.usd >= usd) & (r.n7 >= 3))
    if kind == "single": ok &= r.cnt == 1
    if kind == "multi": ok &= r.cnt > 1
    s = r[ok].sort_values(["t", "id"]).drop_duplicates("id"); s = s[s.groupby("ev").cumcount() < 3].copy()
    u = np.where(s.big, 1e9, s.usd); c = np.select([u < 5e3, u < 5e4], cost[:2], cost[2]) + extra; f = (1 - s.p + c).clip(upper=.995)
    s["fill"] = f; s["cost"] = f + rate * f * (1 - f); s["win"] = 1 - s.yes; s["ret"] = s.win / s.cost - 1; return s
def et(s):
    e = s.groupby("ev").ret.mean(); return len(e), e.mean() / e.std(ddof=1) * np.sqrt(len(e))
def account(s, start, end, size=.025):
    s = s[(s.t >= start) & (s.t < end)].copy(); s["w"] = size / s.groupby(["ev", "t"]).id.transform("size")
    seen = {}; cash = eq = 1.; openb = []; path = [(start, 1.)]; skip = 0
    ev = sorted([(t, 1, g) for t, g in s.groupby("t")] , key=lambda x: x[0])
    def settle(upto):
        nonlocal cash, eq, openb
        for b in sorted([b for b in openb if b[0] <= upto]):
            cash += b[1] * (1 + b[2]); eq += b[1] * b[2]; path.append((b[0], eq))
        openb = [b for b in openb if b[0] > upto]
    for t, _, g in ev:
        settle(t)
        for x in g.itertuples():
            left = size - seen.get(x.ev, 0.); st = min(x.w, left) * eq
            if st <= 1e-9: continue
            if st > cash: skip += 1; continue
            seen[x.ev] = seen.get(x.ev, 0) + st / eq; cash -= st; openb.append((max(x.close, t + 1), st, x.ret))
    settle(end); d = pd.Series([v for _, v in path], index=pd.to_datetime([t for t, _ in path], unit="s").normalize()).groupby(level=0).last()
    d = d.reindex(pd.date_range(d.index[0], pd.Timestamp(end, unit="s"))).ffill(); return d.pct_change().fillna(0), skip, len(openb)
Y = lambda y: pd.Timestamp(f"{y}-01-01").timestamp()
def stats(d):
    e = (1 + d).cumprod(); yrs = len(d) / 365.25; dd = (e / e.cummax() - 1).min(); return dict(cagr=round((e.iloc[-1] ** (1 / yrs) - 1) * 100, 1), sharpe=round(d.mean() / d.std() * 365.25 ** .5, 2), dd=round(-dd * 100, 1), yr=((1 + d).groupby(d.index.year).prod() - 1).mul(100).round(1).to_dict())
def book(cells={2025: (.20, .50), 2026: (.35, .50)}, end="2026-12-22", **k):
    s = pd.concat([(lambda z: z[(z.t >= Y(y)) & (z.t < Y(y + 1))])(signals(lo, hi, **k)) for y, (lo, hi) in cells.items()]).drop_duplicates("id")
    d, sk, op = account(s, Y(min(cells)), pd.Timestamp(end).timestamp()); return s, d, sk
if __name__ == "__main__":
    for nm, k in {"as described, fee 5% flat": {}, "fee 0": dict(rate=0), "px 12h older for big": dict(bigp="px_safe"), "big dropped": dict(big="drop"), "+1c": dict(extra=.01), "+2c": dict(extra=.02)}.items():
        s, d, sk = book(**k); n, t = et(s); print(f"{nm:28s} bets {len(s)} ev {n} t {t:.2f} mean {s.ret.mean():+.3f} yes {1-s.win.mean():.3f} big {s.big.mean():.2f} skip {sk}", stats(d))
    s, d, _ = book(); y = pd.to_datetime(s.t, unit="s").dt.year; print(s.groupby([y, "big"]).agg(n=("ret", "size"), r=("ret", "mean"), p=("p", "mean"), yes=("yes", "mean")).round(3))
