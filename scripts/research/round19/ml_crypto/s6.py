"""Stage 6: daily facts + hourly facts, decided once a day at 00 UTC and filled at 01 UTC; mixing rules that handle fading facts."""
from sdf import *
p = P8(); X, cols = load8(p)
hc = [c for c in cols if not c.startswith("d_")]; dc = [c for c in cols if c.startswith("d_")]
names = ["mean", "sign", "soft2", "maximin", "ridge1", "ridge10", "hl365_mean", "hl180_mean", "hl365_ridge3", "hl365_soft2"]
SR = {}
for H in (21, 42):
    for nm, cs in (("hourly", hc), ("daily", dc), ("both", cols)):
        t = time.time(); R = Rff(p, X, cs, H, 0); T, B = chain(R, names, cs, per=1095)
        T["avg"] = sum(T.values()) / len(names)
        for k, W in T.items():
            x, tu = pnl(p, W, parts=True); x = day(x); SR[H, nm, k] = x
            log("s6", f"8h {nm} H{H} {k} to{tu['2022':].mean() * 3:.2f}", x)
        print(f"{time.time() - t:.0f}s", flush=True); del R, T
pd.to_pickle(SR, ME / "data/s6.pkl")
