"""The Nasdaq day half bigger than the US money, because half the margin is free: 1x, 1.5x, 2x with 8% kept free; plain and beside Fix Clock 3x; and with half its edge."""
from o2 import *
import o3
if __name__ == "__main__":
    W = world(0); rows = []
    for a in ("steady", "aggressive", "moonshot"):
        c_, fc, fu = ACC[a]; b = None
        for size, cush, fix, half in ((1., 0., 0, 0), (1., .08, 0, 0), (1.5, .08, 0, 0), (2., .08, 0, 0), (1., .08, 3., 0), (1.5, .08, 3., 0), (1., .08, 0, 1), (1.5, .08, 0, 1), (2., .08, 0, 1)):
            EX.clear(); OVER.clear(); EX["m"] = pd.Series(cush, pd.bdate_range("2015-01-01", "2026-12-31")); V = put_day(*W, NEW, c_, fc, fu, size=size, moc=True); mean = STATE["room"]["2022":].mean() * size; menu = NEW + ["dayh"]
            if half: h = V[0]["dayh"]["2022":].mean() / 2; R_ = V[0].copy(); k = R_["dayh"].notna() & (R_["dayh"] != 0); R_.loc[k, "dayh"] -= h * len(R_["2022":]) / k["2022":].sum(); room = V[0]["dayh"] / size; V = margin((R_, V[1], V[2], V[3]), "dayh", R_["dayh"].dropna(), V[1]["dayh"].dropna(), .6, size)
            if fix: f1, f2, h = o3.bk(fix, .5)(W[0], c_, fc, fu); V = margin(V, "xfix", f1, f2, h); menu = menu + ["xfix"]
            r = row(V, "x", menu, c_, fc, fu, "net", KEEP[a]); b = b or r; g, g2 = gain(r["x"], b["x"]), gain(r["x2"], b["x2"]); ad = add(r, b); print(f"{a} day half {size}x cushion {cush} fix {fix} half edge {half}: mean size {mean:.2f} plan {r['plan']} bad {r['bad']} | 2x {r['plan2']} {r['bad2']} | add {ad} 2x {add(r, b, True)} | tested gain {g['gain']} ({g['glo']} to {g['ghi']}, t {g['t']}) 2x {g2['gain']}", flush=True)
