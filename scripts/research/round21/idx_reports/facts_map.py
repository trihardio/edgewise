"""What each fact in a report was worth: excess return (over liquid stocks of the same days) of the top and bottom fifth, ranked against reports filed in the
60 sessions before (known that evening). t-values on filing-week averages."""
import pathlib, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
D = pathlib.Path(__file__).resolve().parent / "data"
FEAT = "g_np sue_a sue_e sue_p sue_s g_ytd g_sales g_pbt g_core sue_core accel seq d_gm d_om om gm acc d_cfo cfo_a g_cfo g_rec turn roe ttm_p q4_p bm lev d_lev d_ar d_inv d_cash late d_late hour aud watch m20 m60 up200 hi rsm r5 m252 vol60 gap d1 v20 mcap".split()


def prank(e, cols, win=60, key="t"):
    """Percentile of a report among those filed in the last `win` sessions, itself included."""
    e = e.sort_values("time").reset_index(drop=True); t = e.t.to_numpy(); lo = np.searchsorted(t, t - win); hi = np.arange(len(e))
    for c in cols:
        x = e[c].to_numpy(float); o = np.full(len(e), np.nan)
        for i in range(len(e)):
            w = x[lo[i]:hi[i] + 1]; w = w[np.isfinite(w)]
            if len(w) >= 40 and np.isfinite(x[i]): o[i] = ((w < x[i]).sum() + .5 * (w == x[i]).sum()) / len(w)
        e["r_" + c] = o.astype("float32")
    return e


def tw(x, wk): m = x.groupby(wk).agg(["mean", "size"]); m = m[m["size"] > 0]; w = np.sqrt(m["size"]); a = (m["mean"] * w).sum() / w.sum(); s = np.sqrt((w ** 2 * (m["mean"] - a) ** 2).sum()) / w.sum(); return a / s if s > 0 else np.nan


if __name__ == "__main__":
    e = pd.read_parquet(D / "events.parquet"); cut = sys.argv[2] if len(sys.argv) > 2 else "2100-01-01"
    for h in (1, 5, 10, 20, 40, 60, 120): e.loc[e.time > pd.Timestamp(cut) - pd.Timedelta(days=1.5 * h + 3), [f"x{h}", f"f{h}"]] = np.nan          # nothing after the cut may enter a mean
    e = e[(e.time <= cut) & (e.v20 >= 1.5e9) & (e.px >= 60) & (e.late < 200)]
    e = prank(e, FEAT); e.to_parquet(D / "ranked.parquet"); wk = e.time.dt.strftime("%G%V"); hs = [int(h) for h in (sys.argv[1] if len(sys.argv) > 1 else "5,20,60").split(",")]
    print(len(e), "base", {h: round(100 * e[f"x{h}"].mean(), 2) for h in hs}, "median", {h: round(100 * e[f"x{h}"].median(), 2) for h in hs}); rows = []
    for c in FEAT:
        r = e["r_" + c]; R = {"f": c, "n": int(r.notna().sum())}
        for h in hs:
            x = e[f"x{h}"].clip(-.6, 1.5)
            for n, m in (("hi", r > .8), ("lo", r < .2)): R[f"{n}{h}"] = 100 * x[m].mean(); R[f"t{n}{h}"] = tw(x[m & x.notna()], wk[m & x.notna()])
        rows.append(R)
    d = pd.DataFrame(rows).set_index("f").round(1); d.to_csv(D / "map.csv"); print(d.to_string())
