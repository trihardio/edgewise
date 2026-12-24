"""Weekend Snap-Back, final: US stock perps trade on while the shares are shut; fade what they did alone, get out when the shares are back.
Windows follow the exchange calendar (NYSE holidays): reference 21:00 UTC on the last trading day, signal 19:00 and fill 20:00 UTC on the day before the next trading day, out 03:00 UTC on that trading day.
On an ordinary weekend this is the rule frozen on 24 December 2026 (Friday 21:00, Sunday 19:00 / 20:00, Monday 03:00)."""
import sys
from t01b_weekend import *
import warnings; warnings.filterwarnings("ignore")
W = Path(__file__).parent; H = pd.Timedelta(hours=1); DAY = pd.Timedelta(days=1)
HOL = pd.DatetimeIndex("2026-01-01 2026-01-19 2026-02-16 2026-04-03 2026-05-25 2026-06-19 2026-07-03 2026-09-07 2026-11-26 2026-12-25 2027-01-01 2027-01-18".split())
def closures(a, b, holidays=True):
    """(last trading day, next trading day) for every break of the market longer than one night"""
    d = pd.bdate_range(a, b); d = d[~d.isin(HOL)] if holidays else d; return [(x, y) for x, y in zip(d[:-1], d[1:]) if (y - x).days > 1]
class Data:
    def __init__(s, kinds=("EQUITY",)): O, V, F = load(kinds); s.O, s.F = O.asfreq("h"), F.asfreq("h").fillna(0); s.v = V.asfreq("h").fillna(0).rolling(336, min_periods=72).mean() * 24; b = pd.read_parquet(W / "data/btc_1h.parquet"); s.B = pd.Series(b.o.values, pd.to_datetime(b.t, unit="ms")).reindex(s.O.index).ffill(); at = s.O.index.hour == 21; s.lO, s.lB = np.log(s.O[at]).diff(), np.log(s.B[at]).diff()
def trades(D_, w, thr=.01, sig=19, out=3, lo=1e6, cap=.10, gross=1.0, btc=None):
    """positions of one closure: name -> weight, and what each made from fill to exit (price, funding)"""
    ref, day0, x = w[0] + 21 * H, w[1] - DAY, w[1] + out * H; s, e = day0 + sig * H, day0 + (sig + 1) * H; O = D_.O
    if ref not in O.index or x not in O.index: return None
    m = O.loc[s] / O.loc[ref] - 1; k = (D_.v.loc[ref] > lo) & m.notna() & O.loc[e].notna(); m = m[k]
    if len(m) < 8: return None
    d = m - m.median(); d = d[d.abs() > thr]
    if btc is not None and len(d):   # skip a move that Bitcoin explains: 60-day beta x its own move since the reference
        a = D_.lO.loc[ref - 60 * DAY:ref, d.index]; b = D_.lB.loc[a.index]; be = (a.sub(a.mean()).mul(b - b.mean(), axis=0).mean() / b.var()).where(a.notna().sum() > 12, 0).fillna(0); d = d[be * (D_.B.loc[s] / D_.B.loc[ref] - 1) * np.sign(d) / d.abs() <= btc]
    p = -np.sign(d); g = (O.loc[x].fillna(O.loc[e]) / O.loc[e] - 1)[d.index]; f = D_.F.loc[e + H:x, d.index].sum()
    return pd.DataFrame({"move": d, "w": p * min(cap, gross / max(len(d), 1)), "g": g, "fund": f, "side": p})
def book(D_, wins, fee=5e-4, slip=5e-4, **k):
    r = {}
    for w in wins:
        z = trades(D_, w, **k)
        if z is not None: r[w[1]] = ((z.w * (z.g - z.fund)).sum() - 2 * z.w.abs().sum() * (fee + slip), len(z), z.w.abs().sum(), z.w.sum())
    return pd.DataFrame(r, index=["r", "n", "gross", "net"]).T
GRID = [dict(thr=a, sig=b, out=c, btc=q) for q in (None, .2) for a in (.005, .01, .015, .02, .03) for b in (11, 15, 19, 21) for c in (1, 2, 3, 4, 6)]
def rolling(D_, wins, first=6, top=5, **k):
    M = pd.DataFrame({i: book(D_, wins, **g, **k).r for i, g in enumerate(GRID)}).dropna(how="all").fillna(0); o, C = {}, {}
    for i in range(first, len(M)): q = M.iloc[:i]; c = (q.mean() / q.std()).nlargest(top).index; o[M.index[i]] = M.iloc[i][c].mean(); C[M.index[i]] = [tuple(GRID[j].values()) for j in c]
    return pd.Series(o), C, M
def line(lab, r):
    r = r.dropna(); c = (1 + r).cumprod(); mo = r.groupby(r.index.to_period("M")).apply(lambda z: (1 + z).prod() - 1); yrs = (r.index[-1] - r.index[0]).days / 365.25 + 7 / 365
    print(f"{lab:44s} n{len(r)} mean {r.mean()*1e4:+.0f}bp median {r.median()*1e4:+.0f} t {t(r):.1f} | total {(c.iloc[-1]-1)*100:.1f}% in {yrs:.2f} years = {(c.iloc[-1]**(1/yrs)-1)*100:.1f}% a year, sharpe {r.mean()/r.std()*(len(r)/yrs)**.5:.2f}, fall {(1-c/c.cummax().clip(lower=1)).max()*100:.1f}%, worst {r.min()*100:.2f}%, won {(r>0).mean():.0%}, green months {(mo>0).mean():.0%} of {len(mo)}", flush=True)
if __name__ == "__main__":
    slip = float(sys.argv[1]) * 1e-4 if len(sys.argv) > 1 else 5e-4; X = Data(); wins = closures("2026-01-28", "2026-12-24"); old = closures("2026-01-28", "2026-12-24", False); print("names", X.O.shape[1], "last price", X.O.index[-1], "closures", len(wins), "slip a side bp", slip * 1e4)
    a, b = book(X, old, slip=slip), book(X, wins, slip=slip); line("frozen rule, plain weekends", a.r); line("SIMPLE: exchange calendar", b.r); line("  2x fee and slip", book(X, wins, fee=1e-3, slip=2 * slip).r); line("  simple, Bitcoin filter", book(X, wins, slip=slip, btc=.2).r); line("  simple, filter, 2x costs", book(X, wins, slip=2 * slip, fee=1e-3, btc=.2).r)
    o, C, M = rolling(X, wins, slip=slip); line("ROLLING: best 5 of 200 on earlier closures", o); o2, _, _ = rolling(X, wins, fee=1e-3, slip=2 * slip); line("  2x fee and slip", o2); line("  simple rule, same closures", b.r.reindex(o.index)); print("  versions positive", (M.mean() > 0).mean(), "last choice", C[max(C)][:3])
    print("  without the best month:"); mo = o.groupby(o.index.to_period("M")).sum(); line("  rolling, best month out", o[o.index.to_period("M") != mo.idxmax()]); print("  rolling by month %", {str(k): round(v * 100, 1) for k, v in mo.items()})
    z = pd.concat([trades(X, w).assign(day=w[1]) for w in wins if trades(X, w) is not None]); net = z.side * (z.g - z.fund) - 2 * (5e-4 + slip); print(f"trades of the simple rule {len(z)}: won {(net>0).mean():.0%}, mean {net.mean()*1e4:+.0f}bp, average winner {net[net>0].mean()*1e4:+.0f}bp, average loser {net[net<=0].mean()*1e4:+.0f}bp, worst {net.min()*100:.1f}%, net after costs; names {z.index.nunique()}, a closure {len(z)/z.day.nunique():.0f}, gross {b.gross.mean():.2f}, net {b.net.mean():+.2f}")
    days_ = pd.date_range(o.index[0], "2026-12-21"); [r.reindex(days_).fillna(0).rename("ret").rename_axis("date").to_csv(W / f"returns_{n}.csv") for n, r in (("weekend_snapback", o), ("weekend_snapback_simple", book(X, wins, slip=slip, btc=.2).r))]; z.to_parquet(W / "data/final_trades.parquet")
    for q in ("2026-02-16", "2026-04-06", "2026-05-26", "2026-06-22", "2026-07-06", "2026-09-08", "2026-11-27"): d = pd.Timestamp(q); print("  holiday closure to", q, "simple" , None if d not in b.index else f"{b.r[d]*1e4:+.0f}bp ({int(b.n[d])} names)")
    assert len(closures("2026-05-18", "2026-05-29")) == 1 and closures("2026-05-18", "2026-05-29")[0][1] == pd.Timestamp("2026-05-26")
