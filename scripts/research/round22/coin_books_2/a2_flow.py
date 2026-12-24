"""The live Flow Book v2 (vol target, trend, band) as it is and with held parts, on the same days and costs."""
from held import *
p = panel(); d, ret, net, al, cl, side = (p[k] for k in ("d", "ret", "net", "al", "cl", "side")); a = d.searchsorted(pd.Timestamp("2020-04-01")); sh = p["sh"]
raw, tr = sh(p["Z"]["flow_raw"])[a:], sh(p["Z"]["trend"])[a:]; ret, net, al, cl, d = ret[a:], net[a:], al[a:], cl[a:], d[a:]
HOLDS = {7: 1 / 4, 14: 1 / 4, 5: 1 / 6, 10: 1 / 6, 20: 1 / 6}; R = {}
def go(nm, W, base=None, band=.002, sd=side, k=1.):
    x, tn = acct(W, ret, net, al, sd, band, k); x = pd.Series(x, d)["2021":]; R[nm] = x; line(nm, x, R.get(base), tn[d >= "2021"].mean()); return x
if __name__ == "__main__":
    mix = lambda f: [(raw, K, w * f) for K, w in HOLDS.items()]
    go("live, own costs (0.10% memes)", vt(resized(mix(1)) + tr, cl), sd=p["side0"])
    go("live", vt(resized(mix(1)) + tr, cl)); go("live 2x", vt(resized(mix(1)) + tr, cl), k=2)
    M = held(mix(1), ret, net, al); go("held same parts", vt(M + tr, cl), "live"); go("held same parts 2x", vt(M + tr, cl), "live 2x", k=2)
    TH = held([(tr, 5, 1.)], ret, net, al); go("live, trend held 5", vt(resized(mix(1)) + TH, cl), "live"); go("held, trend held 5", vt(M + TH, cl), "live")
    for K in (10, 14, 20, 28): go(f"held {K}", vt(held([(raw, K, 1.)], ret, net, al) + tr, cl), "live"); go(f"resized {K}", vt(resized([(raw, K, 1.)]) + tr, cl), "live")
    go("live band .5%", vt(resized(mix(1)) + tr, cl), "live", band=.005); go("held band .5%", vt(M + tr, cl), "live", band=.005)
    go("held, cap 2x", vt(M + tr, cl, cap=2.), "live"); go("no trend live", vt(resized(mix(1)), cl)); go("no trend held", vt(M, cl), "no trend live")
    pd.DataFrame(R).to_parquet(ME / "data/a2.parquet")
