"""Controls for China's move on Western shares: is it the share's own trend, the Western price, the sector, or luck?"""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from shares import *
rng = np.random.default_rng(5); WINS = (("2005", "2011"), ("2012", "2017"), ("2018", "2024-03"), ("2024-04", "2026"), ("2005", "2026"))
nz = lambda s: (s / s.abs().rolling(250, min_periods=150).mean().shift(1)).clip(-2, 2); roll = lambda d, n: d.rolling(n, min_periods=n * 3 // 4).sum()
def out(nm, f, lag=1): y, y2, h = bk(f, lag); y = live(y); print(f"{nm:52s}", *[f"{sr(y[a:b]):6.2f}" for a, b in WINS], f"{sr(y2[y.index[0]:]):6.2f}", flush=True); log("shares", nm, y, y2); return y
N = (21, 63, 126); avg = lambda g: sum(g(n).fillna(0) for n in N) / len(N)
a = out("China, 21 63 126 together", avg(sig)); out("  filled a day later", avg(sig), 2); out("  filled a week later", avg(sig), 6)
own = lambda n: nz(roll(E, n)).where(sig(n).notna()); b = out("share's own trend, same days", avg(own)); print("   correlation of the two", round(a.corr(b), 2))
dm = lambda f: f.sub(f.mean(axis=1), axis=0); out("China, ranked: long some, short others", dm(avg(sig))); out("own trend, ranked", dm(avg(own)))
j = pd.concat([a, b], axis=1).dropna().set_axis(["a", "b"], axis=1); X = np.column_stack([np.ones(len(j)), j.b]); be, *_ = np.linalg.lstsq(X, j.a, rcond=None); e = j.a - X @ be; print(f"   China beside own trend: {100*be[0]*252:.1f}% a year, t {be[0]/(e.std()/len(j)**.5):.1f}, beta {be[1]:.2f}; own size: China {100*a.mean()*252:.1f}% a year, swings {100*a.std()*ANN:.0f}%")
goods = [g for g in MAP if g in cr]; keep = dict(MAP); q = []
for i in range(100):
    p = rng.permutation(len(goods)); MAP.clear(); MAP.update({goods[p[k]]: keep[goods[k]] for k in range(len(goods))}); q.append(sr(live(bk(avg(sig))[0])))
MAP.clear(); MAP.update(keep); real = sr(a); print(f"   goods dealt to the wrong shares: mean {np.mean(q):.2f}, 95% {np.percentile(q, 95):.2f}, as good {np.mean(np.array(q) >= real):.0%}; real {real:.2f}")
f = avg(sig); q = [sr(live(bk(f.shift(int(rng.integers(120, 1500))))[0])) for _ in range(100)]; print(f"   late signals: mean {np.mean(q):.2f}, 95% {np.percentile(q, 95):.2f}, as good {np.mean(np.array(q) >= real):.0%}"); print("   by year", yearly(a))
a.rename("ret").rename_axis("date").to_csv(H / "returns_china_goods_western_shares.csv")
