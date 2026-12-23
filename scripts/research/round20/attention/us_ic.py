"""US map: quintiles of each Wikipedia attention feature, raw and with price moves taken out."""
from us_lib import *
r = oo(); u = universe(); u &= np.isfinite(np.load(O / "F_a7.npy")); keep = u.any(0); print("names", keep.sum(), {y: int(u[days.year == y].sum(1).mean()) for y in range(2016, 2027)})
R = np.array(ld("R")); lr = np.log1p(np.clip(R, -.95, None)); r5, r21, r126 = roll(lr, 5), roll(lr, 21), roll(lr, 126); med = lambda x: np.abs(x - np.nanmedian(np.where(u, x, np.nan), 1, keepdims=True)); mc = np.log(np.where(np.array(ld("MC")) > 0, np.array(ld("MC")), np.nan)); dv = np.log(np.where(np.array(ld("DV20")) > 0, np.array(ld("DV20")), np.nan))
Z = [med(lr), lr, med(r5), r5, med(r21), r21]; F = lambda k: np.load(O / f"F_{k}.npy")
for k in sys.argv[1].split(","):
    if k == "att_mc": x = resid(F("logv"), u, [mc, dv, r126])
    elif k.endswith("_q"): x = resid(F(k[:-2]), u, Z + [r126])
    else: x = F(k)
    evaluate("us_wiki", k, x, u, r, holds=(1, 5, 21) if k[:2] in ("a1", "a3", "zs") else (5, 21, 63))
