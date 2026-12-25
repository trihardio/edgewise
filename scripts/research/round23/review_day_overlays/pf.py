"""What each claim does to the finished round 23 account. Simulator: portfolio lab's base23.py. Overlays, margin arithmetic and the shortfall count are mine. usage: pf.py margin|picks|fix"""
import sys; sys.dont_write_bytecode = True
import numpy as np, pandas as pd; from pathlib import Path
H = Path(__file__).resolve().parent; D = H / "data"; sys.path.insert(0, str(H.parent / "portfolio"))
import base23 as B
from base23 import M, put_day, row, gain, add, summ, ACC, KEEP, OVER, STATE, END
NEW = ["f_net", "l_net", "v_new", "t_new", "engineA", "desk_new"]; plain = B.used; EXTRA = [0.]
def used2(w, m, desk, small=.5, moc=False): u = plain(w, m, desk, small, moc); e = EXTRA[0]; return u + (e.reindex(u.index).fillna(0) + .08 if isinstance(e, pd.Series) else e)
B.used = used2; W = B.world(0); R = W[0]
def used_by_day(a):
    c, fc, fu = ACC[a]; o = []
    for y in range(2015, 2027): w, m = B.plain_alloc(R, max(y, 2022), NEW, c, fc, fu); u = plain(w, m, "desk_new", .5, True).reindex(pd.bdate_range("2015-01-01", "2026-12-31")).ffill(); u = u.fillna(u["2022":].median()); o.append(u[u.index.year == y])
    return pd.concat(o)
def rd(p): return pd.read_csv(p, index_col=0, parse_dates=True).iloc[:, 0]
def overlay(V, n, s1, s2, h=.5):
    A, A2, T, G = (z.copy() for z in V); M.PL[n] = "us"; M.G[n] = 0.; M.WHEN[n] = "now"; M.ALL[n] = (None, "us", 0, h, None, 0, None, "USD", "now"); n in M.NAMES or M.NAMES.append(n); i = (A.index >= s1.index[0]) & (A.index <= END)
    for Z, s in ((A, s1), (A2, s2)): z = s.reindex(A.index); z[i] = z[i].fillna(0); Z[n] = z
    t = M.plan(A, [n]).loc[n].copy(); r = A.loc[:END, n].dropna(); mu = min(r.mean(), r["2022":].mean()) * 365; t["mean"], t["a"], t["b"] = mu, mu * t.years / (t.years + 2) * h, r.mean() * 365 - 1.75 * t.vol / t.years ** .5; t["plan"] = min(t.a, t.b); t["x2"] = (np.log1p(A.loc[:END, n]).mean() - np.log1p(A2.loc[:END, n]).mean()) * 365; T.loc[n] = t.reindex(T.columns); G[n] = M.dense(A, [n])[n]; OVER[n] = 1.; return A, A2, T, G
def account(a, extra, books=()):
    c, fc, fu = ACC[a]; OVER.clear(); EXTRA[0] = extra; V = put_day(*W, NEW, c, fc, fu, moc=True); room = STATE["room"]; menu = NEW + ["dayh"]
    for n, s1, s2 in books: V = overlay(V, n, s1, s2); menu = menu + [n]
    return row(V, a, menu, c, fc, fu, "net", KEEP[a]), room
def tell(n, r, b): g, g2 = gain(r["x"], b["x"]), gain(r["x2"], b["x2"]); print(f"   {n:32s} plan {r['plan']:.1f} bad {r['bad']:.1f} add {add(r, b)} 2x {add(r, b, True)} tested gain {g['gain']:.2f} t {g['t']:.1f} 2x {g2['gain']:.2f}", flush=True)
if __name__ == "__main__":
    what = sys.argv[1]
    for a in ACC if what != "picks" else ("steady", "aggressive"):
        b, room0 = account(a, 0.); print(a, "base plan", b["plan"], "tested", b["t_yr"], b["t_sr"], b["t_dd"], flush=True); u = used_by_day(a)
        if what == "margin":
            r, room8 = account(a, .08); tell("8% kept free", r, b); s = summ(r["x"]); print("    tested", s["yr"], s["sr"], s["dd"], "2x", summ(r["x2"])["yr"], s["years"], "corr with the lab's file", round(pd.concat([r["x"], rd(H.parent / "day_overlays/returns_account_steady_cushion.csv")], axis=1).dropna().corr().iloc[0, 1], 4) if a == "steady" else "")
            c, fc, fu = ACC[a]; d = M.day(pd.read_csv(H.parent / "review_nq_shares/data/day_mine.csv")); ix = u["2022":"2026-12-22"].index; ix = ix[ix.isin(R["desk_new"].dropna().index)]; us = pd.Series(0., ix)
            for y in range(2022, 2027): w, m = B.plain_alloc(R, y, NEW, c, fc, fu); k = ix.year == y; us[k] = ((w["engineA"] * R["engineA"].reindex(ix).fillna(0) + w["desk_new"] * R["desk_new"].reindex(ix).fillna(0)) / m["us"])[k]
            v = u.reindex(ix); dd = d.reindex(ix).fillna(0); print("    margin used by the US books: middle", round(v.median(), 2), "95%", round(v.quantile(.95), 2), "most", round(v.max(), 2), "over 100% on", int((v > 1).sum()), "of", len(v))
            for cu in (0., .04, .08, .12):
                z = ((1 - v - cu) / .3).clip(0, 1); need = v + .3 * z; q = 1 + us.clip(upper=0) + dd.clip(upper=0) * z - need; q2 = 1 + us.clip(upper=0) - .015 * z - need; q3 = 1 + 2 * us.clip(upper=0) - .03 * z - need; print(f"    keep {cu:.0%}: size {z.mean():.3f}, short on real losses {int((q < -1e-9).sum())} ({q.min():.3f}), bound {int((q2 < -1e-9).sum())} ({q2.min():.3f}), twice that loss inside the day {int((q3 < -1e-9).sum())} ({q3.min():.3f})")
        if what == "fix":
            for n, f in (("lab's fees", "lab"), ("real smallest fees", "real"), ("Tokyo legs only, real fees", "tokyo")):
                s = rd(D / f"fix3_{f}.csv")["2015":]; s2 = rd(D / "fix3_real_x2.csv")["2015":] if f == "real" else rd(D / "fix3_lab_x2.csv")["2015":] - 3 * .5e-4 * (rd(D / "fix3_lab.csv")["2015":] != 0) if f == "lab" else rd(D / "fix3_tokyo_x2.csv")["2015":]; r, _ = account(a, 0., [("xfix", s, s2)]); tell("Fix Clock 3x, " + n, r, b)
        if what == "picks":
            for i in range(5):
                x = pd.read_parquet(D / f"w_{i}.parquet"); x = x[x.w >= .027]; x["w"] = x.w.clip(upper=.04); g = pd.DataFrame(dict(g=x.w, n=x.w * x.side)).groupby(x.d.values).sum(); s1, s2 = rd(D / f"picks_{i}_1x.csv"), rd(D / f"picks_{i}_2x.csv"); size = ((1 - u - .08) / .4).clip(0, 1).reindex(s1.index, method="ffill"); m = ((.5 * g.g + .3 * g.n.abs()).reindex(s1.index).fillna(0) * size); r, _ = account(a, m, [("xday", s1 * size, s2 * size)]); tell(f"Day Picks draw {i} (size {size['2022':].mean():.2f})", r, b)
