"""What each grade, rule file, market state and tier has earned, 2010 to 2026, against the average liquid stock bought the same day (same costs). Writes grades.csv."""
from base import *
from lemma.screener import scan
pd.set_option("display.width", 220); pd.set_option("display.max_columns", 40)
STR = scan.strategies("idx", "swing"); p = pd.read_parquet(D / "picks.parquet"); p = p[p.year >= 2010].copy()
p.loc[np.load(D / "names.npy")[p.j.to_numpy()] == "BPII", ["pr", "best"]] = np.nan          # a halted stock: the engine sells at the gap (-3.6 R), the replay waits (+41 R), so its R is left out
u = pd.read_parquet(D / "uni.parquet", columns=["i", "year", "f5", "f10", "f20"]); u = u[u.year >= 2010]
base = u.groupby("i")[["f5", "f10", "f20"]].mean()
for h in (5, 10, 20): p[f"b{h}"] = p.i.map(base[f"f{h}"])
def t_month(x, d):
    m = x.groupby(d.dt.to_period("M")).mean(); return m.mean() / m.std() * np.sqrt(len(m)) if len(m) > 3 else np.nan
def line(g, q, h=20):
    z = q.dropna(subset=[f"f{h}"]); f = z[f"f{h}"]; pl = z.dropna(subset=["pr"]); pr = pl.pr.clip(-3, 30); d = z.groupby("i")[[f"f{h}", f"b{h}"]].mean(); dt = pd.Series(z.groupby("i").date.first()); ex = d[f"f{h}"] - d[f"b{h}"]
    return dict(group=g, n=len(z), days=len(d), up=100 * (f > 0).mean(), mean=100 * f.mean(), med=100 * f.median(), win=100 * f[f > 0].mean(), loss=100 * f[f <= 0].mean(), rand=100 * z[f"b{h}"].mean(), per_day=100 * d[f"f{h}"].mean(), day_ex=100 * ex.mean(), t=t_month(ex, dt), planR=pr.mean(), planwin=100 * (pr > 0).mean(), hit1R=100 * (pl.best >= 1).mean(), hit2R=100 * (pl.best >= 2).mean())
if __name__ == "__main__":
    out = []
    G = [("all picks", p), ("all, liquid", p[p.liq])] + [(f"grade {'ABCDF'[g]}", p[p.grade == g]) for g in range(5)] + [(f"grade {'ABCDF'[g]} liquid", p[(p.grade == g) & p.liq]) for g in range(5)]
    G += [("fired", p[p.fired]), ("fired, liquid", p[p.fired & p.liq]), ("setting up", p[~p.fired]), ("setting up, liquid", p[~p.fired & p.liq])]
    G += [(f"{'ABCDF'[g]} {'fired' if f else 'setting up'} liquid", p[(p.grade == g) & (p.fired == f) & p.liq]) for g in range(3) for f in (True, False)]
    G += [("old top 3", p[p.pos < 3]), ("old top 3, liquid list", p[p.liq].assign(q=lambda z: z.groupby("i").cumcount()).query("q < 3")), ("old top 3 of fired", p[p.fired].assign(q=lambda z: z.groupby("i").cumcount()).query("q < 3"))]
    G += [(f"regime {r:+d} liquid", p[(p.regime == r) & p.liq]) for r in (1, 0, -1)] + [(f"breadth {a}-{b} liquid", p[(p.breadth >= a) & (p.breadth < b) & p.liq]) for a, b in ((0, .3), (.3, .4), (.4, .5), (.5, .6), (.6, 1.01))]
    G += [(f"{s['name'][:30]} {'fired' if f else 'near'}", p[(p.k == k) & (p.fired == f) & p.liq]) for k, s in enumerate(STR) for f in (True, False)]
    G += [(f"chart checks {a}", p[(p.agree == a) & p.liq]) for a in range(1, 7)] + [("on the do-not-hold list, 2020 on", p[p.ban & p.liq & (p.year >= 2020)]), ("not on it, 2020 on", p[~p.ban & p.liq & (p.year >= 2020)]), ("bad report, 2020 on", p[p.badrep & p.liq & (p.year >= 2020)]), ("no bad report, 2020 on", p[~p.badrep & p.liq & (p.year >= 2020)])]
    G += [(f"tick {a}-{b}%", p[(100 * p.tick >= a) & (100 * p.tick < b)]) for a, b in ((0, .5), (.5, 1), (1, 2), (2, 5), (5, 101))] + [(f"value Rp {a}-{b} bn a day", p[(p.v20 >= a * 1e9) & (p.v20 < b * 1e9)]) for a, b in ((0, .1), (.1, 1), (1, 5), (5, 20), (20, 1e9))]
    G += [(f"neural fifth {n + 1}", p[p.liq & (p.neural.between(n / 5, (n + 1) / 5))]) for n in range(5)] + [("Vote Book holds it", p[p.liq & (p.vote > 0)]), ("Vote Book does not", p[p.liq & ~(p.vote > 0)])]
    for h in (5, 10, 20): out.append(pd.DataFrame([line(n, q, h) for n, q in G if len(q) > 30]).assign(h=h))
    o = pd.concat(out); o.round(3).to_csv(ME / "grades.csv", index=False); print(o[o.h == 20].drop(columns=["h", "rand"]).round(1).to_string(index=False))
