"""Coins somebody wrote an encyclopedia article about against coins nobody did: long the first, short the second, half the money each side, inside the same liquid list. An article counts from the day its views start
(50 of the last 56 days with a reader), articles deleted since are in (coin_titles). Is it only size or age? match = both sides taken in equal parts from each half of the list by traded value (size) or by age.
Costs, slippage, real funding, coins that died included."""
from coin1 import feats, panelise, V, P, L
from lib2 import *
S0 = "2020-09-01"; art = panelise(feats(V))["lvl"].notna(); c = P.c
def book(top, age, match, H, iv, sgn=1):
    u = P.uni(top, 1e6, age); w = (1 / P.vol.clip(lower=.01) if iv else P.vol.notna().astype(float)).where(u); T = 0
    if match == "none": B = [u]
    else: k = (P.rank if match == "size" else P.age).where(u).rank(axis=1, pct=True); B = [k <= .5, k > .5]
    for b in B: l, s = w.where(b & art), w.where(b & ~art); ok = ((b & art).sum(axis=1) >= 5) & ((b & ~art).sum(axis=1) >= 5); T = T + (.5 * l.div(l.sum(axis=1), axis=0).fillna(0) - .5 * s.div(s.sum(axis=1), axis=0).fillna(0)).mul(ok.astype(float), axis=0) / len(B)
    return L.hold(T, H)
def chain(M, n=5): ser = lambda p: p.mean() / p.std(); return pd.concat([M.loc[M.index.year == y, ser(M[M.index.year < y]).sort_values(ascending=False).index[:n]].mean(axis=1) for y in range(2022, 2027)])


if __name__ == "__main__":
    u = P.uni(150, 1e6); print("with article / without, by year", {y: (int(a), int(b)) for y, a, b in zip(range(2020, 2027), (u & art).sum(axis=1).groupby(P.idx.year).median(), (u & ~art).sum(axis=1).groupby(P.idx.year).median())}); D, D2 = {}, {}
    for top in (80, 150, 250):
        for age in (30, 180):
            for match in ("none", "size", "age"):
                for H in (7, 28):
                    for iv in (0, 1): n = f"top{top} age{age} {match} H{H} iv{iv}"; T = book(top, age, match, H, bool(iv)); D[n] = L.pnl(P, T)[S0:]; D2[n] = L.pnl(P, T, k=2)[S0:]; log("coin_notable", n, D[n], 365)
    D, D2 = pd.DataFrame(D), pd.DataFrame(D2); s = D.apply(lambda v: st(v, 365)["sr"]); q = s.index.str.split()
    for j, n in enumerate(("top", "age", "match", "hold", "weights")): print(n, s.groupby([z[j] for z in q]).median().round(2).to_dict())
    show("72 averaged, from 2022", D.mean(axis=1)["2022":], 365); x = chain(D); show("rolling best 5", x, 365, "coin_notable"); show("  2x cost", chain(D2), 365); x.rename("ret").rename_axis("date").to_csv(ME / "out/coin8_roll5.csv")
    T = book(150, 30, "none", 28, True); T = T.shift(1).fillna(0); g = T * P.net; show("long side alone (half money)", g.where(T > 0).sum(axis=1)["2022":], 365); show("short side alone (half money)", g.where(T < 0).sum(axis=1)["2022":], 365)
    rng = np.random.default_rng(1); A0 = art.to_numpy(); has = np.flatnonzero(A0.any(0)); start = np.array([np.argmax(A0[:, j]) for j in has]); born = np.array([np.argmax(P.age.notna().to_numpy()[:, j]) for j in range(A0.shape[1])]); r = []
    for i in range(100):                                                                    # luck: articles handed to random coins listed within 90 days of the real one, from the same day on
        F_ = np.zeros_like(A0); used = set()
        for j, t in zip(has, start):
            k = [z for z in np.flatnonzero(np.abs(born - born[j]) <= 90) if z not in used]; z = rng.choice(k) if k else j; used.add(z); F_[t:, z] = True
        art = pd.DataFrame(F_, P.idx, P.cols); m = pd.DataFrame({h: L.pnl(P, book(150, 30, "none", h, True))[S0:] for h in (7, 28)}).mean(axis=1)["2022":]; r.append(st(m, 365)["sr"])
    a = st(D[["top150 age30 none H7 iv1", "top150 age30 none H28 iv1"]].mean(axis=1)["2022":], 365)["sr"]; r = np.array(r); print(f"luck, same listing dates: real Sharpe {a:.2f} against {r.mean():.2f} +- {r.std():.2f}, beats {(r < a).mean():.2f}")
