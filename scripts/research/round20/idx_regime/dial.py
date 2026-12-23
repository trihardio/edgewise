"""Sizing dial: a score between 0 and 1 from ranks of a few slow measures against their own past three years, turned into a share of the book, moved only when it differs enough."""
from rg import *
rank = lambda s, n=750: s.rolling(n, min_periods=300).rank(pct=True)


def feats(F, Y):
    """Every measure is turned so that high = good for IDX."""
    X = F.X; f = {}; pc = lambda s, n: s.pct_change(n, fill_method=None)
    f["br50"] = F.br50.ewm(span=10).mean(); f["br200"] = F.br200.ewm(span=5).mean(); f["brl200"] = F.brl200.ewm(span=5).mean(); f["nhnl"] = F.nhnl60.ewm(span=10).mean(); f["adv"] = F.adv.ewm(span=20).mean(); f["x200"] = X / X.rolling(200).mean(); f["x60"] = pc(X, 60)
    f["ew"] = (lambda e: e / e.rolling(50).mean())((1 + F.ewa.fillna(0)).cumprod())
    f["y60"] = -Y.ID10.diff(60); f["y20"] = -Y.ID10.diff(20); sp = Y.ID10 - Y["_TNX"]; f["spr60"] = -sp.diff(60); f["spr200"] = -(sp - sp.rolling(200, min_periods=180).mean()); f["y200"] = -(Y.ID10 - Y.ID10.rolling(200, min_periods=180).mean()); f["y2_60"] = -Y.ID2.diff(60)
    f["idr60"] = -pc(Y.IDR, 60); f["idr20"] = -pc(Y.IDR, 20); f["idr200"] = -Y.IDR / Y.IDR.rolling(200, min_periods=180).mean(); f["dxy"] = -pc(Y["DX-Y.NYB"], 120)
    f["rv"] = -X.pct_change().rolling(20).std(); f["crash"] = -F.crash.rolling(20).mean(); f["vix"] = -Y["_VIX"].ewm(span=10).mean(); f["eem"] = pc(Y.EEM, 60); f["emb"] = pc(Y.EMB / Y.IEF, 60); f["hyg"] = pc(Y.HYG / Y.IEF, 60); f["fxi"] = pc(Y.FXI, 60)
    f["coal"] = pc(Y[["ARLP", "NHC.AX"]].pct_change(fill_method=None).mean(axis=1).add(1).cumprod(), 60); f["palm"] = pc(Y[["2445.KL", "F34.SI"]].pct_change(fill_method=None).mean(axis=1).add(1).cumprod(), 60); f["nick"] = pc(Y["NICK.L"], 60); f["copr"] = pc(Y["HG-F"], 60)
    f["flow"] = (F.fnet / F.val).rolling(20).mean(); f["flow60"] = (F.fnet / F.val).rolling(60).mean()
    return pd.DataFrame(f)


def size(score, lo=.2, hi=.8, floor=0., band=.2, cap=1.):
    """Straight line from `floor` at score lo to `cap` at hi; the position moves only when the wish is at least `band` away, or at either end."""
    w = (floor + (cap - floor) * ((score - lo) / (hi - lo)).clip(0, 1)).to_numpy(); o = np.empty(len(w)); cur = cap
    for i, x in enumerate(w):
        if np.isfinite(x) and (abs(x - cur) >= band or (x in (floor, cap) and x != cur)): cur = x
        o[i] = cur
    return pd.Series(o, score.index)


def apply(w, b, cash, side=BOOKSIDE, lag=2):
    p = w.shift(lag).reindex(b.index).ffill().fillna(1); return p * b + (1 - p) * cash.reindex(b.index) - p.diff().abs().fillna(0) * side


def line(n, r, ref=None):
    m = met(r); s = f"{n:30s} {m['cagr']:5.1f}% Sh {m['sh']:4.2f} DD {m['dd']:4.1f} vol {m['vol']:4.1f} cal {m['cagr'] / m['dd']:4.2f}"
    if ref is not None: k = r.std() / ref.std(); c = met(ref * k); s += f" | constant size at this vol {c['cagr']:5.1f}% DD {c['dd']:4.1f}"
    return s


if __name__ == "__main__":
    F, Y, cash, idx = load(); f = feats(F, Y); R = rank(f); B = books(idx); mix = B[["leaders", "neural", "trend", "rescue"]]["2011":].fillna(0).mean(axis=1); un = pd.read_parquet(D / "gate1_10_ret.parquet")["none"].astype(float)["2008":]; tr = B[["trend", "rescue"]]["2008":].mean(axis=1).fillna(0); nx = F.bs["2008":]
    sets = {"200-day avg on/off": None, "breadth 40% on/off": None, "br50": ["br50"], "yield": ["y60"], "rupiah": ["idr60"], "br+yield": ["br50", "y60"], "br+y+idr": ["br50", "y60", "idr60"], "br+y+idr+eem+rv": ["br50", "y60", "idr60", "eem", "rv"], "all local": ["br50", "br200", "nhnl", "x200", "y60", "spr200", "idr60", "rv"], "outside only": ["eem", "vix", "hyg", "emb", "coal", "copr", "dxy"], "everything": list(f.columns.drop(["flow", "flow60"]))}
    for tag, b, sd in (("four-book mix 2011-26", mix, .007), ("trend+rescue 2008-26", tr, .007), ("leaders without gate 2008-26", un, .007), ("next-100 basket 2008-26", nx, .008)):
        print("==", line(tag, b))
        for n, c in sets.items():
            for fl in (0, .5):
                if c is None: w = ((F.X > F.X.rolling(200).mean()) if "200" in n else F.br50 > .4) * (1. - fl) + fl
                else: w = size(R[c].mean(axis=1), floor=fl, lo=.3 if len(c) > 1 else .2, hi=.7 if len(c) > 1 else .8)
                print(line(f"{n} fl{fl}", apply(w, b, cash, sd), b), "turn/yr", round(float(w[b.index[0]:].diff().abs().sum() / len(b) * 243), 1), "avg", round(float(w[b.index[0]:].mean()), 2))
