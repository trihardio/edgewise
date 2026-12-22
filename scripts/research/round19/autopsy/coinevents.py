"""Does a virtual trade's outcome in a coin predict that coin's next 1/3/7/14 days against the alt market? Events from the stored plans, returns from the daily panel."""
from dipbook import *
from plans import load as lp
n = pd.Series(np.zeros(1))
R1 = px.pct_change(fill_method=None).clip(-.9, 3); EX = R1.sub(idx, axis=0).where(liq <= 150)
CE = EX.fillna(0).cumsum()
def fwd(day, coin, h):
    """sum of excess returns on days day..day+h-1 (day's 00:00 is after the event)"""
    i = day.to_numpy() - I0; j = np.array([ci.get(c, -1) for c in coin]); ok = (i > 0) & (i + h - 1 < ND) & (j >= 0)
    out = np.full(len(i), np.nan); V = CE.to_numpy(); L = (liq <= 150).to_numpy()
    out[ok] = V[i[ok] + h - 1, j[ok]] - V[i[ok] - 1, j[ok]]; ok2 = ok.copy(); ok2[ok] = L[i[ok], j[ok]]; out[~ok2] = np.nan
    return out
ci = {c: k for k, c in enumerate(px.columns)}
def rep(nm, day, coin):
    o = [nm, len(day)]
    for h in (1, 3, 7, 14):
        x = pd.DataFrame(dict(d=day.to_numpy(), r=fwd(day, coin, h))).dropna(); m = x.r.mean(); b = x.groupby(x.d // max(14, h)).r.agg(["sum", "size"])
        t = m / (((b["sum"] - m * b["size"]) ** 2).sum() ** .5 / len(x)); o.append(f"{h}d {m * 100:+.2f}% t{t:.1f}")
        if h == 7: y = (x.groupby(pd.to_datetime(x.d * 86400, unit="s").dt.year).r.mean() * 100).round(1).tolist()
    print(*o, y)
for kind in ("intraday_k24", "swing_k1"):
    d2 = lp(kind); d2 = d2[d2.perp]
    for s in ("long", "short"):
        x = d2[d2.side == s]; rep(f"{kind[:5]} {s} plan made", (x.t_dec // 86400).astype(int) + (0 if kind[0] == "s" else 1), x.coin)
        f = x[x.L_hold_filled]; e = (f.L_hold_exit_ts // 86400).astype(int) + 1
        rep(f"{kind[:5]} {s} filled", (f.L_hold_fill_ts // 86400).astype(int) + 1, f.coin)
        rep(f"{kind[:5]} {s} stopped", e[f.L_hold_r < -.5], f.coin[f.L_hold_r < -.5]); rep(f"{kind[:5]} {s} won", e[f.L_hold_r > .5], f.coin[f.L_hold_r > .5])
        u = x[~x.L_hold_filled]; rep(f"{kind[:5]} {s} unfilled", (u.t_dec // 86400).astype(int) + (11 if kind[0] == "s" else 1), u.coin)
