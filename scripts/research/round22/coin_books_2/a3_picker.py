"""Winner Picker: average of all 48 cells and the January choice, resized (live) or held. Costs with memecoins at 1% a side."""
from held import *
p = panel(); d, ret, net, al, cl, side = (p[k] for k in ("d", "ret", "net", "al", "cl", "side")); a = d.searchsorted(pd.Timestamp("2021-06-01")); sh = lambda W: p["sh"](W)[a:]
Q = np.load(ME / "data/picker.npz"); ret, net, al, d0, d = ret[a:], net[a:], al[a:], d, d[a:]; mk = Q["mk"].astype(float); R = {}
pair = lambda A: sh((A + mk * A.sum(1, keepdims=True)) / 2)
def go(nm, W, base=None, band=0., sd=side, k=1.):
    x, tn = acct(W, ret, net, al, sd, band, k); x = pd.Series(x, d)["2022":]; R[nm] = x; line(nm, x, R.get(base), tn[d >= "2022"].mean()); return x
if __name__ == "__main__":
    for tag, S in (("avg", {H: Q["av"].astype(float) / 3 for H in (7, 14, 28)}), ("chosen", {H: Q[f"c{H}"].astype(float) for H in (7, 14, 28)})):
        tot = sum(S.values()); sl = lambda f=None: [(pair(A), f or H, 1.) for H, A in S.items()]
        go(f"{tag} live, own costs", resized(sl()), sd=p["side0"]); go(f"{tag} live", resized(sl())); go(f"{tag} live 2x", resized(sl()), k=2)
        B = held(sl(), ret, net, al); go(f"{tag} held same parts", B, f"{tag} live"); go(f"{tag} held same parts 2x", B, f"{tag} live 2x", k=2); go(f"{tag} held, band .2%", B, f"{tag} live", band=.002); go(f"{tag} live, band .2%", resized(sl()), f"{tag} live", band=.002)
        for K in (7, 14, 28, 42): go(f"{tag} held {K}", held([(pair(tot), K, 1.)], ret, net, al), f"{tag} live"); go(f"{tag} resized {K}", resized([(pair(tot), K, 1.)]), f"{tag} live")
        L = [(sh(A) / 2, H, 1.) for H, A in S.items()]; m = [(sh(mk * A.sum(1, keepdims=True)) / 2, H, 1.) for H, A in S.items()]
        go(f"{tag} coins held, market resized", held(L, ret, net, al) + resized(m), f"{tag} live"); go(f"{tag} coins resized, market held", resized(L) + held(m, ret, net, al), f"{tag} live")
        h = held(L, ret, net, al); go(f"{tag} coins held, market = coins' value", h + sh(mk) * h.sum(1, keepdims=True), f"{tag} live")
    pd.DataFrame(R).to_parquet(ME / "data/a3.parquet")
