"""One change at a time on four neighbouring leaders books (10 or 15 names, breadth gate or none). Medians; 2006-19 beside 2020-26."""
from cache import *
from concurrent.futures import ProcessPoolExecutor
P, F, S = fast(); idx = P["idx"]; a, b = idx.searchsorted(pd.Timestamp("2006-01-01")), len(idx); cut = idx.searchsorted(pd.Timestamp("2020-01-01")) - a
C = P["Cf"]; up = (F["ma50"] > F["ma200"]) & (C > F["ma50"]) & F["U"]; one1 = np.ones(len(idx), bool); br = F["br"]
r1 = np.vstack([np.zeros((1, C.shape[1])), C[1:] / C[:-1] - 1]); r5 = np.vstack([np.zeros((5, C.shape[1])), C[5:] / C[:-5] - 1]); atrp = F["a14"] / C; ext = C / F["ma50"] - 1
ma20 = pd.DataFrame(C).rolling(20).mean().to_numpy("float32"); F["ma20"] = ma20; vr = F["val"] / (pd.DataFrame(F["val"]).rolling(20).mean().shift(1).to_numpy() + 1)
stale = (pd.DataFrame(P["H"] == P["L"]).rolling(20).mean() > .2).to_numpy(); X = P["X"]; xv = pd.Series(X).pct_change().rolling(20).std().to_numpy() * 243 ** .5
base = up & (F["rsm"] >= .9) & (F["hi"] >= .95); K0 = F["rsm"]
ramp = lambda q, lo=.5, hi=1.5: np.where(np.isfinite(q), lo + (hi - lo) * np.clip((q - .9) / .1, 0, 1), lo).astype("float32")
V = {"base": {}, "delay: buy stop over the high": dict(entry="stop"), "hi>=.98": dict(s=base & (F["hi"] >= .98)), "hi>=.90": dict(s=up & (F["rsm"] >= .9) & (F["hi"] >= .9)), "hi=1 (new high only)": dict(s=base & (F["hi"] >= .9999)),
     "top 5%": dict(s=base & (F["rsm"] >= .95)), "top 15%": dict(s=up & (F["rsm"] >= .85) & (F["hi"] >= .95)), "res&smooth": dict(s=base & (F["res"] >= .8)), "6m also": dict(s=base & (F["r6"] >= .7)),
     "no chase r1<10%": dict(s=base & (r1 < .10)), "no chase r5<20%": dict(s=base & (r5 < .20)), "ext<40%": dict(s=base & (ext < .4)), "atr%<6": dict(s=base & (atrp < .06)), "atr%<8": dict(s=base & (atrp < .08)), "atr%>3": dict(s=base & (atrp > .03)),
     "atr%>1.5": dict(s=base & (atrp > .015)), "price>=100": dict(s=base & (P["R"] >= 100)), "price>=200": dict(s=base & (P["R"] >= 200)), "no stale bars": dict(s=base & ~stale), "volume up vr>1": dict(s=base & (vr > 1)), "3bn+": dict(s=base & (F["v20"] >= 3e9)),
     "key res": dict(key=F["res"]), "key mom": dict(key=F["rmom"]), "key 6m": dict(key=F["r6"]), "key near high": dict(key=F["hi"]), "key high ATR": dict(key=atrp), "key low ATR": dict(key=-atrp), "key random": dict(seed=1, key=np.random.default_rng(1).random(C.shape).astype("float32")),
     "exit ma50": dict(ma="ma50"), "exit ma20": dict(ma="ma20", tm=None), "no ma exit": dict(ma=None), "trail 3.5": dict(tm=3.5), "trail 5": dict(tm=5.), "cap 60": dict(T=60), "cap 120": dict(T=120), "first stop 2": dict(st=2.), "first stop 5": dict(st=5.),
     "pyr +1R half x1": dict(pyr=1., pmax=1, padd=.5, wx=2), "pyr +1R full x1": dict(pyr=1., pmax=1, padd=1., wx=2), "pyr +1R half x3": dict(pyr=1., pmax=3, padd=.5, wx=3), "pyr +2R full x2": dict(pyr=2., pmax=2, padd=1., wx=3), "pyr .5R half x4": dict(pyr=.5, pmax=4, padd=.5, wx=3),
     "gate exit": dict(gate_exit=True), "br>.5": dict(gate=br > .5), "br>.3": dict(gate=br > .3), "br rising or >.5": dict(gate=(br > .5) | (br > np.roll(br, 10))), "bull": dict(gate=F["bull"]), "x50": dict(gate=F["x50"]), "calm index": dict(gate=xv < .25),
     "risk 1% cap 1/N": dict(eq_w=False, risk=.01, wx=1), "risk 1.5% cap 2/N": dict(eq_w=False, risk=.015, wx=2)}


def one(v):
    out = []
    for N in (10, 15):
        for g in (br > .4, one1):
            kw = dict(key=K0, N=N, eq_w=True, T=None, tm=3., entry="open", gate=g) | V[v]; s = kw.pop("s", base); kw["wmax"] = kw.pop("wx", 1.) / N; g = kw["gate"]
            e, T = sim(P, F, s & g[:, None], a, b, **kw); r = e.pct_change().fillna(0); out.append((*met(r), *met(r.iloc[:cut]), *met(r.iloc[cut:]), e.attrs["expo"] * 100, len(T) / 21, *[years(r)[y] for y in (2008, 2015, 2018, 2022, 2023, 2026)]))
    return v, np.median(out, 0)


if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex: X = list(ex.map(one, V))
    M = pd.DataFrame([x[1] for x in X], [x[0] for x in X], "cagr sh dd c1 s1 d1 c2 s2 d2 expo n/y 08 15 18 22 23 26".split()).round(2); M.to_csv(ME / "out/addons.csv"); M[["cagr", "dd", "c1", "d1", "c2", "d2", "expo", "n/y"]] = M[["cagr", "dd", "c1", "d1", "c2", "d2", "expo", "n/y"]].round(0).astype(int); print(M.to_string())
