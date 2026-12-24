"""Path luck of the wide band, market exposure, eight sets, top 50, December, noise-after-t test of the formula engine."""
from attack import *
from my_run import _mm
def jit(z, n=20, seed=3, **k):
    g = np.random.default_rng(seed); r = [chainacct((z * (1 + g.uniform(-.01, .01, z.shape))).astype(np.float32), **k) for _ in range(n)]; s = [stats(d) for d in r]
    m = pd.concat(r, axis=1).mean(axis=1); return r, s, m
def show(n, s): print(f"{n:44} cagr mean {np.mean([a['cagr'] for a in s]):.1f} ({min(a['cagr'] for a in s):.1f} to {max(a['cagr'] for a in s):.1f}) Sharpe {np.mean([a['sh'] for a in s]):.2f} ({min(a['sh'] for a in s):.2f} to {max(a['sh'] for a in s):.2f}) fall {np.mean([a['dd'] for a in s]):.1f} | " + " ".join(f"{y%100}:{np.mean([a['yrs'][y] for a in s]):+.0f}({min(a['yrs'][y] for a in s):.0f}..{max(a['yrs'][y] for a in s):.0f})" for y in range(2022, 2027)), flush=True)
if __name__ == "__main__":
    z = np.load(D / "lab_six_0.2.npy"); zp = np.load(D / "lab_six_past.npy")
    show("lab scale, targets jittered 1%", jit(z)[1]); r, s, m = jit(zp); show("past scale, targets jittered 1%", s); r2 = jit(zp, 6, mult=2.)[1]; show("  2x cost", r2)
    med = sorted(range(len(s)), key=lambda i: s[i]["cagr"])[len(s) // 2]; dp = r[med]; out("the middle run, saved", dp); dp.rename("ret").rename_axis("date").to_csv(D / "median_run.csv")
    w = dp.resample("W").sum(); print("weekly t", round(w.mean() / w.std() * len(w) ** .5, 2), "winning weeks", round((w > 0).mean() * 100, 1), "without 2026", stats(dp, b="2025-12-31"))
    e8 = sum(norm(labsum([b], 0)[0]) for b in SIX + ["m_neu_4_0_0", "m_new_3_0_0"]) / 8; z8 = norm(e8); np.save(D / "lab_eight_past.npy", z8); r8, s8, _ = jit(z8, 10); show("eight sets (no choice of set), past scale", s8); r8[0].rename("ret").rename_axis("date").to_csv(D / "eight.csv")
    qv = pd.DataFrame({y: 0 for y in ()}); 
    mk = pd.Series(np.load(D / "mk.npy"), ix).resample("D").sum(); bt = pd.Series(_mm["R"][pos["BTCUSDT"]].astype(float), ix).resample("D").sum(); J = pd.concat([dp, mk, bt], axis=1, keys=["x", "m", "b"]).dropna(); A = np.c_[np.ones(len(J)), J.m, J.b]; be, *_ = np.linalg.lstsq(A, J.x, rcond=None); e = J.x - A @ be; se = np.sqrt(e.var() * np.linalg.inv(A.T @ A)[0, 0]); print("against average coin and BTC: betas", be[1:].round(3), "left a year", round(be[0] * 36500, 1), "t", round(be[0] / se, 2))
