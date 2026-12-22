"""Entry days of the 11 weak IDX rules (app engine) on my spliced panel -> data/sig.npz. `cut DATE n`: same on data cut at DATE, compared with the full run."""
import sys, pathlib; ME = pathlib.Path(__file__).parent; ROOT = ME.parents[3]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts/research/round15/w5_other_existing")]
import warnings; warnings.filterwarnings("ignore")
import numpy as np, pandas as pd; from multiprocessing import Pool
STEMS = ["idx-calm-uptrend-v3", "idx-calm-uptrend-v4", "idx-calm-uptrend-v5", "idx-elliott-wave3-swing-v10", "idx-elliott-wave3-swing-v11", "idx-harmonic-prz-swing-v2", "idx-turtle-breakout-sweep",
         "idx-turtle-breakout-sweep-v2", "idx-near-high-squeeze-release-momentum", "idx-daily-prior-day-high-break", "idx-daily-gap-down-reversal"]
def init():
    global S, build, D
    import common as C; from edgewise.backtest import engine; from edgewise.strategies.spec import load_spec
    C.pin_idx_regime(); S = [load_spec(ROOT / f"strategies/{s}.yaml") for s in STEMS]; build = engine.build_signals
    z = np.load(ME / "data/splice.npz", mmap_mode="r"); D = {k: z[k] for k in ("O", "H", "L", "C", "val", "tr", "days", "names")}
def work(a):
    j, cut = a; k = np.where(D["tr"][:, j] & (D["days"] <= cut))[0]; m = np.zeros((len(S), len(D["days"])), bool)
    if len(k) < 60: return j, m, 0
    c = D["C"][k, j].astype(float)
    df = pd.DataFrame(dict(open=D["O"][k, j].astype(float), high=D["H"][k, j].astype(float), low=D["L"][k, j].astype(float), close=c, volume=D["val"][k, j] / c), index=pd.DatetimeIndex(D["days"][k]).tz_localize("Asia/Jakarta").tz_convert("UTC")); df.attrs["symbol"] = "IDX:" + str(D["names"][j]); err = 0
    for i, sp in enumerate(S):
        try: m[i, k] = build(sp, df)["long_entry"].to_numpy(bool)
        except Exception as e: err += 1; print(STEMS[i], D["names"][j], str(e)[:80])
    return j, m, err
if __name__ == "__main__":
    z = np.load(ME / "data/splice.npz"); n = len(z["names"]); T = len(z["days"]); cut = np.datetime64("2030-01-01"); js = range(n)
    if sys.argv[1] == "cut": cut = np.datetime64(sys.argv[2]); js = np.random.default_rng(3).choice(n, int(sys.argv[3]), False)
    out = np.zeros((len(STEMS), T, n), bool); err = 0
    with Pool(2, init) as p:
        for j, m, e in p.imap_unordered(work, [(int(j), cut) for j in js], 8): out[:, :, j] = m; err += e
    if sys.argv[1] == "cut":
        f = np.load(ME / "data/sig.npz")["S"][:, :, js]; g = out[:, :, js]; d = z["days"] <= cut; print("cut", cut, "signals", g[:, d].sum(), "full", f[:, d].sum(), "different", (g[:, d] != f[:, d]).sum())
    else:
        np.savez_compressed(ME / "data/sig.npz", S=out); print("errors", err)
        for i, s in enumerate(STEMS):
            t = np.where(out[i].any(1))[0]; print(s, out[i].sum(), z["days"][t[0]] if len(t) else None, z["days"][t[-1]] if len(t) else None)
