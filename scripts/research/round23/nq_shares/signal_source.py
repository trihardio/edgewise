"""Decide on Binance's QQQ and SPY perpetuals (free, live, no key), trade real QQQ shares at the real share prices, with the final rule of claim.py. Only sessions since April 2026.
Prints how often both sources want the same position and what the difference costs."""
from claim import *
D = shares.D
def grid(tag):
    sym = {"NQ": "QQQUSDT", "ES": "SPYUSDT"}[tag]
    d = pd.read_parquet(D / f"bn_{sym}_1m.parquet"); d.time = d.time.astype("datetime64[ns, UTC]"); f = D / f"bn_{sym}_1m_tmp.parquet"; d.to_parquet(f); shares.build("BN" + tag, [f]); f.unlink()
def perp(t, p):
    grid(t); lib.COST["BN" + t] = .01; g = lib.G("BN" + t, path=D / f"grid_BN{t}.npz"); keep = np.isin(g.days, p.days)
    for c in ("open", "high", "low", "close", "volume", "pv"): setattr(g, c, getattr(g, c)[keep])
    g.days = g.days[keep]; g.after_full = p.g.after_full[np.isin(p.days, g.days)]              # the perpetual also trades on weekends, so its own count of sessions is wrong
    nb.factor = lambda *_: np.ones(len(g.days)); s = nb.P(g); s.div = np.zeros(len(g.days)); s.moc = s.x[:, 77]; return s
if __name__ == "__main__":
    ps, R, r, ws = setup(); own = {t: parts(p, votes_end=74) for t, p in ps.items()}; per = {}
    for t, p in ps.items():
        a = parts(perp(t, p), votes_end=74); b = own[t]; k = pd.Index(b["days"]).get_indexer(a["days"]); print(t, "sessions on both", len(k), "missing", (k < 0).sum())
        c = {x: b[x][k] for x in ("fill", "O", "e16", "div")} | {x: a[x] for x in ("band", "fade", "night", "orb", "days")}; c["orb_in"] = c["orb_out"] = b["orb_in"][k]; per[t] = c; m = np.arange(len(k)) >= 16; x, y = a["band"][m], b["band"][k][m]
        print(t, "sessions", int(m.sum()), "band positions: correlation", round(np.corrcoef(x.ravel(), y.ravel())[0, 1], 3), "opposite sign", round(((x * y) < 0).mean(), 4), "| night votes: correlation", round(np.corrcoef(a["night"][m], b["night"][k][m])[0, 1], 3), "equal", round((a["night"][m] == b["night"][k][m]).mean(), 3))
    first = str(per["NQ"]["days"][16].date()); q0, w1 = one(ps, own, ws, HG); q2, _ = one(ps, per, ws, HG)
    for u in (("day", "night"), ("day",), ("night",)):
        x, y = (simulate(q, w1, 25e3, first=first, use=u, **KW) for q in (q0, q2)); d = y - x
        print(f"{'+'.join(u):10s} {first} on, {len(x)} days: decided on the fund {100 * x.sum():5.1f}% (Sharpe {nb.sh(x):.2f}), on the perpetual {100 * y.sum():5.1f}% ({nb.sh(y):.2f}), days correlate {x.corr(y):.3f}, difference {d.mean() * 1e4:+.2f} bp a day, t {d.mean() / d.std() * len(d) ** .5:+.1f}")
