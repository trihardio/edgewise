"""Fund choice with the market in it: forecast over the average fund + beta x expected market move while credit is weak. -> data/tilt.pkl"""
from shield import *
nav = np.nan_to_num(R); a3 = avg.rolling(3).sum()
Bf = np.full(R.shape, np.nan, "f4"); r3 = pd.DataFrame(R, ix).rolling(3).sum(); v = a3.rolling(250, min_periods=200).var(); m1, m2 = a3.rolling(250, min_periods=200).mean(), r3.rolling(250, min_periods=200).mean()
cv = r3.mul(a3, axis=0).rolling(250, min_periods=200).mean().sub(m2.mul(m1, axis=0)); Bf = (cv.div(v, axis=0) * .7 + .3).clip(0, 2.5).shift(1).to_numpy("f4")
f3 = [np.where(elig, p[k], np.nan) * s for k, s in (("mix", 1), ("lin5", 1), ("fm", .5))]; sd = [np.nanstd(z[:1500]) for z in f3]; ens = sum(z / s for z, s in zip(f3, sd)) / 3 * np.mean(sd[:2])
s0 = ix.searchsorted(pd.Timestamp("2003-01-01")); gm = G2 = (G["spy200"] + G["avg100"] + G["avg50"] + G["cr50"] + G["vol20"]) / 5
if __name__ == "__main__":
    out = {}; WW = {}
    for K in (10, 20, 30):
        for lam in (2, 3):
            for kap in (0, .005, .01, .02):
                sig = ens - np.nan_to_num(Bf - 1) * (gm.to_numpy()[:, None] * kap)      # gm is already lagged one day
                xx, w, cd = book(sig, R, p["C"].astype("f8"), K, lam, s0); xx = pd.Series(xx, ix); nm = f"K{K} lam{lam} k{kap}"
                B = betas(w, HSX := ["SPY", "TLT", "CR"], 250, 60); y = sized(xx, w, HSX, B, G["cr50"], .15, 40, 1.0)[0]; y0 = sized(xx, w, [], None, None, .15, 40, 1.0)[0]
                out[nm] = xx; out[nm + "|h"] = y; out[nm + "|v"] = y0; a, b_, c = st(xx["2006":]), st(y["2006":]), st(y0["2006":]); WW[nm] = w.astype("f2")
                print(f"{nm:18} raw {a['cagr']:5.1f} sr {a['sr']:.2f} dd {a['dd']:.0f} | vol-sized {c['cagr']:5.1f} {c['sr']:.2f} {c['dd']:.0f} | +hedge {b_['cagr']:5.1f} {b_['sr']:.2f} {b_['dd']:.0f} | 16+ {st(y['2016':])['cagr']} {st(y['2016':])['sr']} | cost {100*252*cd[s0:].mean():.1f}", flush=True)
    pd.to_pickle(pd.DataFrame(out), D / "tilt.pkl"); np.savez_compressed(D / "tilt_W.npz", **WW)
