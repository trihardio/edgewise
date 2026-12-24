"""ECHO BOOK: names that move with a company that reported overnight, bought (or shorted) at the first trade of 09:31, closed at 15:59, net beta hedged with QQQ. Real minutes (data/mr3). Rolling chain by year.
Signal (known 09:31): sum over linked names that reported of link x (first print / yesterday's close - 1, less beta x QQQ, in daily sd, cut at 10). Names that reported themselves are out."""
from lab import *
import csv
fs = sorted((D / "mr3").glob("*.parquet")); x = pd.concat([pd.read_parquet(f) for f in fs]); x = x[~((x.yerr.abs() > .03) | x.qmiss)]; got = np.zeros(T, bool); mm = {f.stem for f in fs}; got[[str(d)[:7] in mm for d in days]] = True; REP = np.isin(pd.to_datetime(days).month, (1, 2, 4, 5, 7, 8, 10, 11)); print("months in", len(fs), "sessions covered", int(got.sum()), "last", max(mm))
k = events(); k = k[k.prt & k.when.isin(["A", "B"])][["rd", "q", "sd"]].rename(columns={"rd": "t"}); z_ = k.merge(x, on=["t", "q"]); s_ = z_.sd.clip(.008); H30, HPM = (np.full((T, N), np.nan, "f4") for _ in range(2)); H30[z_.t, z_.q] = (z_.g_o30 / s_).clip(-10, 10); HPM[z_.t, z_.q] = np.where(z_.npm >= 3, (z_.g_pm / s_).clip(-10, 10), np.nan)
PI = np.array(np.load(D / "peer_i.npy")); PW = np.array(np.load(D / "peer_w.npy")); ms = np.unique(mon); mi = np.searchsorted(ms, mon); cols = ["t", "q"] + [c for c in x.columns if c.startswith(("r_", "g_"))] + ["v5"]
r = pd.read_parquet(D / "ra6.parquet"); v = r.merge(x[cols], on=["t", "q"]); p, w = PI[mi[v.t], v.q], PW[mi[v.t], v.q]
for nm, H_ in (("s30", H30), ("spm", HPM)): a = H_[v.t.values[:, None], p]; h = np.isfinite(a) & (w >= .2); v[nm] = (np.where(h, w, 0) * np.nan_to_num(a)).sum(1)
r8 = pd.read_parquet(D / "ra8.parquet").rename(columns={"sg": "s8"}); BE = np.nan_to_num(np.array(np.load(D / "beta.npy", mmap_mode="r")), nan=1.); w8 = r8[["t", "q", "s8", "mc", "dv", "y", "sd", "own", "oc"]].merge(x[cols], on=["t", "q"]); w8["be"] = BE[w8.t - 1, w8.q]
v["kind"] = 0; w8["kind"] = 1; w8["s30"] = w8.s8; key = set(zip(v.t, v.q)); V = v.merge(r8[["t", "q", "s8"]], on=["t", "q"], how="left"); V["s8"] = V.s8.fillna(0); only8 = w8[[(a, b) not in key for a, b in zip(w8.t, w8.q)]]; print("report-led rows", len(v), "other-led rows", len(only8))
def run(g, s, px="r_o31", rt=10e-4, hc=5e-4, cap=.1, side=0, det=False):
    """g rows, s signed signal; equal money, cap a name, 1x gross at most. rt = round trip on the stock, hc = QQQ a side"""
    s_ = np.sign(np.asarray(s)); y = g[px].values; ok = np.isfinite(y) & (np.abs(y) < .5) & ((side == 0) | (s_ == side)); t = g.t.values[ok]; s_, y, b = s_[ok], y[ok], g.be.values[ok]; n = np.bincount(t, minlength=T); w = np.minimum(cap, 1 / np.maximum(n, 1))[t]
    o = np.bincount(t, w * (s_ * y - rt), minlength=T) - 2 * hc * np.abs(np.bincount(t, w * s_ * b, minlength=T)); return (o, n) if det else o
def show(lab, o, n=None, y0=2013, cash=False):
    m = got & (yr >= y0) & REP; a = o[m]; e = np.cumprod(1 + a); act = a[a != 0]; py = 168                 # 168 = sessions in the eight report months of a year
    dd = (1 - e / np.maximum.accumulate(np.r_[1, e])[1:]).max(); c = np.exp(np.log1p(a).mean() * py) - 1; yy = yr[m]; print(f"{lab:40s} CAGR {100 * c:5.1f} Sh {a.mean() / a.std() * np.sqrt(py):5.2f} DD {100 * dd:3.0f} days {len(act):4d}/{m.sum()} green {100 * (act > 0).mean():.0f}% mean {1e4 * act.mean():+.0f}", "names %.0f" % n[m][n[m] > 0].mean() if n is not None else "", "|", " ".join(f"{b % 100}:{1e4 * a[yy == b].mean() * py / 100:+.0f}" for b in np.unique(yy)), flush=True); return a.mean() / a.std()
UN = {"<100m": lambda g: (g.dv < 1e8), "<100m, 5$+ any size": lambda g: (g.dv < 1e8) & (g.mc < 1e10), "<200m": lambda g: g.dv < 2e8, "20-100m": lambda g: g.dv.between(2e7, 1e8), "all": lambda g: g.dv > 0}
if __name__ == "__main__":
    print("per year: percent a year in the report months sampled so far. 1x, before cash interest"); A_ = v.s30.abs()
    for th in (1.5, 2, 2.5, 3.5):
        g = v[UN["<100m"](v) & (A_ > th)]
        for rt in (10e-4, 20e-4, 30e-4): o, n = run(g, g.s30, rt=rt, det=True); show(f"report-led |s|>{th} <100m rt{rt * 1e4:.0f}", o, n)
    g = v[UN["<100m"](v) & (A_ > 2)]
    for px in ("r_o30", "r_mid", "r_o32", "r_o35", "r_o45"): show(f"|s|>2 <100m rt20 entry {px[2:]}", run(g, g.s30, px=px, rt=20e-4))
    show("|s|>2 long only rt20", run(g, g.s30, rt=20e-4, side=1)); show("|s|>2 short only rt20", run(g, g.s30, rt=20e-4, side=-1))
    for u in UN: g = v[UN[u](v) & (A_ > 2)]; show(f"|s|>2 {u} rt20", run(g, g.s30, rt=20e-4))
    g = v[UN["<100m"](v) & (v.spm.abs() > 2)]; show("pre-market >2 at 09:31 rt20", run(g, g.spm, rt=20e-4)); show("pre-market >2 at the auction rt10", run(g, g.spm, px="r_o30", rt=10e-4)); show("pre-market >2 auction = mid of minute rt15", run(g, g.spm, px="r_mid", rt=15e-4))
    g = only8[UN["<100m"](only8) & (only8.s8.abs() > 2)]; show("other leaders |s|>2 <100m rt20", *run(g, g.s8, rt=20e-4, det=True)); g = only8[UN["<100m"](only8) & (only8.s8.abs() > 3)]; show("other leaders |s|>3 rt20", *run(g, g.s8, rt=20e-4, det=True)); show("other leaders |s|>3 short rt20", run(g, g.s8, rt=20e-4, side=-1))
    rng = np.random.default_rng(3); g = v[UN["<100m"](v) & (A_ > 2)]; z = [run(g, rng.choice([-1., 1.], len(g)), rt=20e-4) for _ in range(200)]; m = got & REP; print("random sides 200x: Sharpe mean %.2f best %.2f" % (np.mean(q_ := [a[m].mean() / a[m].std() * 168 ** .5 for a in z]), np.max(q_)))
