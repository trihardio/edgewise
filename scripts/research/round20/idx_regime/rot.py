"""Rotation: a share w of the money runs the round 19 IDX books, the rest sits in an off-asset (rupiah cash, dollar bills, SPY, gold, half and half), all in rupiah. Rolling choice of dial, mapping and off-asset.
Costs per unit moved: 0.7% on the IDX side, 0.5% on the dollar side (0.4% rupiah conversion, 0.05% ETF, slippage), nothing for rupiah cash."""
from dial import *
import itertools
SETS = {"br50": ["br50"], "br+y": ["br50", "y60"], "br+y+i": ["br50", "y60", "idr60"], "mix5": ["br50", "y60", "idr60", "eem", "rv"], "local": ["br50", "br200", "nhnl", "x200", "y60", "spr200", "idr60", "rv"], "localnoy": ["br50", "br200", "nhnl", "x200", "idr60", "rv"], "all": None}
HY = {"h5/3": (.5, .3), "h6/4": (.6, .4), "h7/4": (.7, .4), "h8/5": (.8, .5)}; LIN = {"lin.2-.8": (.2, .8), "lin.1-.6": (.1, .6), "lin.4-.9": (.4, .9)}


def setup():
    F, Y, cash, idx = load(); f = feats(F, Y); R = rank(f); SETS["all"] = list(R.columns.drop(["flow", "flow60"])); B = books(idx)
    four = B[["leaders", "neural", "trend", "rescue"]]; on = four.mean(axis=1).fillna(0)                       # 2008-10: trend and rescue only
    fx = Y.IDR.pct_change(fill_method=None).fillna(0); bill = (Y["_IRX"].ffill().shift(1) / 100 * pd.Series(idx, idx).diff().dt.days / 365).fillna(0)
    us = lambda s: (1 + s.pct_change(fill_method=None).fillna(0)) * (1 + fx) - 1
    off = {"cash": cash, "usd": (1 + bill) * (1 + fx) - 1, "spy": us(Y.SPY), "gld": us(Y.GLD)}; off["sg"] = .5 * off["spy"] + .5 * off["gld"]
    return F, Y, cash, idx, R, B, on, off


def dials(F, R):
    o = {}
    for s, c in SETS.items():
        q = rank(R[c].mean(axis=1))
        for h, (hi, lo) in HY.items(): o[f"{s}|{h}"] = pd.Series(np.where(q > hi, 1., np.where(q < lo, 0., np.nan)), q.index).ffill().fillna(1)
        for h, (lo, hi) in LIN.items(): o[f"{s}|{h}"] = size(q, lo, hi)
    return pd.DataFrame(o)


def rot(w, on, off, offname, floor=0., side_on=.007, side_off=.005, lag=2, k=1.):
    p = (floor + (1 - floor) * w).shift(lag).reindex(on.index).ffill().fillna(1); return p * on + (1 - p) * off.reindex(on.index).fillna(0) - p.diff().abs().fillna(0) * k * (side_on + (0 if offname == "cash" else side_off))


def chain(R, k=10, start=2011, by="sharpe"):
    out, picks = [], {}
    for y in range(start, 2027):
        h = R.loc[:str(y - 1)]; m = mets(h); s = m.sh if by == "sharpe" else m.cagr / m.dd.clip(lower=5); p = s.sort_values(ascending=False).index[:k]; out.append(R[p].loc[str(y)].mean(axis=1)); picks[y] = list(p)
    return pd.concat(out), picks


if __name__ == "__main__":
    F, Y, cash, idx, R, B, on, off = setup(); W = dials(F, R); on = on["2008":]; base = {"x200|": (F.X > F.X.rolling(200).mean()) * 1., "br4|": (F.br50 > .4) * 1., "x50/200|": (F.X.rolling(50).mean() > F.X.rolling(200).mean()) * 1.}
    for n, r in off.items(): print(line("off-asset " + n, r["2008":]))
    print(line("IDX books alone", on), yrs(on)); Z = {}
    for (d, w), (n, r), fl in itertools.product(list(W.items()) + list(base.items()), off.items(), (0, .3, .5)): Z[f"{d}|{n}|{fl}"] = rot(w, on, r, n, fl)
    Z = pd.DataFrame(Z); Z.to_parquet(D / "rot.parquet"); M = mets(Z["2011":]); M["cal"] = M.cagr / M.dd; M[["s", "h", "off", "fl"]] = [c.split("|") for c in M.index]; print("versions", len(M))
    for k in ("s", "h", "off", "fl"): print(M.groupby(k)[["cagr", "sh", "dd", "cal"]].median().round(2).to_string(header=k == "s"))
    dl = ~M.s.isin(["x200", "br4", "x50/200"])
    for n, m in (("dial, any off-asset", dl), ("dial, rupiah cash", dl & (M.off == "cash")), ("dial, spy+gold", dl & (M.off == "sg")), ("200-day", M.s == "x200"), ("breadth 40%", M.s == "br4"), ("50/200", M.s == "x50/200")):
        for by in ("sharpe", "calmar"):
            r, p = chain(Z.loc[:, m], min(10, int(m.sum()) // 3), by=by); print(line(f"{n} {by}", r, on["2011":]), yrs(r) if by == "sharpe" else ""); 
            if n == "dial, any off-asset": print("   ", p[2011][:2], p[2018][:2], p[2026][:3])
    for s in (.5, .6, .7, .8):
        for n in ("cash", "sg"): r = s * on + (1 - s) * off[n].reindex(on.index); print(line(f"fixed {s:.0%} IDX, rest {n}", r["2011":]))
