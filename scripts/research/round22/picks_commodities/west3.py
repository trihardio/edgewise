"""West with honest prices after 28 March 2024: real funds where one exists, else the Yahoo front with only its known roll day repaired. Then every version again and the family mix."""
from chain import *
from funds import funds
import sys
FUND = dict(CRUDE_W="USO", GASOILINE="UGA", GAS_US="UNG", GOLD="GLD", SILVER="SLV", PLAT="PPLT", PALLAD="PALL", COPPER="COPA.L", CORN="CORN", WHEAT="WEAT", SOYBEAN="SOYB", SUGAR11="CANE", COFFEE="COFF.L", COCOA="COCO.L", COTTON2="COTN.L", LIVECOW="CATL.L", LEANHOG="HOGS.L")
EXP = {**{c: (14, (3, 5, 7, 9, 12)) for c in ("CORN", "WHEAT", "REDWHEAT", "OATIES")}, "SOYBEAN": (14, (1, 3, 5, 7, 8, 9, 11)), "SOYMEAL": (14, (1, 3, 5, 7, 8, 9, 10, 12)), "SOYOIL": (14, (1, 3, 5, 7, 8, 9, 10, 12)), "RICE": (14, (1, 3, 5, 7, 9, 11)), "HEATOIL": (31, range(1, 13)), "CRUDE_W": (21, range(1, 13)), "GAS_US": (27, range(1, 13)), "FEEDCOW": (29, (1, 3, 4, 5, 8, 9, 10, 11))}
CUT = pd.Timestamp("2024-03-28")
def repaired(c, ix):
    """Front future's own move; on the one day near each expiry when it jumps against a contract still listed, that contract's move."""
    a, d = (pd.read_parquet(M19 / f"x_{k}.parquet")[c].reindex(ix).where(lambda x: x > 0) for k in ("front", "def")); a, d = a.pct_change(fill_method=None), d.pct_change(fill_method=None); g = (a - d).abs(); lim = 3 * g.rolling(60, min_periods=15).median().shift(1); day, mons = EXP[c]; r = a.copy(); n = 0
    for y in range(2021, 2027):
        for mo in mons:
            t0 = pd.Timestamp(y, mo, min(day, pd.Timestamp(y, mo, 1).days_in_month)); w = g[t0 - pd.Timedelta(days=4):t0 + pd.Timedelta(days=5)].dropna()
            if len(w) and w.max() > lim.get(w.idxmax(), np.inf): r[w.idxmax()] = d[w.idxmax()]; n += 1
    return r, n
def panel3(check=False):
    m, px, r, k, s = panel(); f, _ = funds(); new = r.index > CUT; ix = r.index; r = r.copy(); src = {}
    for c in C:
        if c in FUND: x = f[FUND[c]].reindex(ix); x = x.fillna(0) if x.notna().any() else x; src[c] = FUND[c]
        elif c in EXP: x, n = repaired(c, ix); x = x.fillna(0); src[c] = f"front, {n} rolls repaired"
        else: x = pd.Series(np.nan, ix); src[c] = "ends"
        r.loc[new, c] = x[new]
    lvl = (1 + r[new].fillna(0)).cumprod().where(r[new].notna()); base = px[:CUT].ffill().iloc[-1]; px = px.copy(); px.loc[new] = lvl * base; k = k.copy(); s = s.copy(); k.loc[new] = np.nan; s.loc[new] = np.nan
    if check:
        wk = lambda y: (1 + y.fillna(0)).resample("W-WED").prod() - 1; print("source after March 2024:", src); print("repaired front against the fund: weekly correlation / gap a year, 2022 to March 2024, 2024-04 to 2025-12, 2026")
        for c in ("CORN", "WHEAT", "SOYBEAN", "GAS_US", "CRUDE_W"):
            x, n = repaired(c, ix); q = pd.concat([wk(f[FUND[c]]), wk(x)], axis=1).dropna(); print(f"  {c:9s}", *[f"{g.corr().iloc[0, 1]:.2f}/{5200 * (g.iloc[:, 0] - g.iloc[:, 1]).mean():.0f}" for g in (q["2022":"2024-03"], q["2024-04":"2025"], q["2026":])], "rolls", n)
    return m, px, r, k, s
def build():
    m, px, r, k, s = panel3(True); cost = costs(m, px.index, C); F = signals(px, r, k, s); O = own(px, r, k); S = stocks(px.index); P = pool(F, r, cost, "all") | pool(F, r, cost, "group") | pool(O, r, cost, "own") | pool(S, r, cost, "own"); pd.to_pickle(P, D / "pool3.pkl"); return m, px, r, cost, P
def mix(P, r, cost, show=True, share=1/3, lag=2, fams=None):
    """Families choose for themselves; each family's book at 10% risk and at most 1x; the mix is the plain average of the families that hold something, again at most 1x and 10% risk."""
    W = family_mix(P, share=share); W = {g: w for g, w in W.items() if w.abs().sum().sum() > 0 and (fams is None or g in fams)}; B = {g: scale(w, r, cost) for g, w in W.items()}; on = sum((b.abs().sum(axis=1).rolling(20, min_periods=1).max() > 0).astype(float) for b in B.values()); M = sum(B.values()).div(on.replace(0, np.nan), axis=0).fillna(0)
    q = scale(M, r, cost); return q, B
if __name__ == "__main__":
    m, px, r, cost, P = build(); q, B = mix(P, r, cost)
    for g, b in B.items(): y, y2 = live(run(b, r, cost, 1)), run(b, r, cost, 2); line("family " + g, y, y2, b); log("west3 family", g, y, y2[y.index[0]:])
    for nm, w in (("families equal", q), ("families equal, best tenth", mix(P, r, cost, share=.1)[0]), ("families equal, all with a profit", mix(P, r, cost, share=1.)[0])): y, y2 = live(run(w, r, cost, 1)), run(w, r, cost, 2); line(nm, y, y2, w); log("west3 mix", nm, y, y2[y.index[0]:]); print("    ", {a: float(b) for a, b in stat(y).items()}, "gross", round(float(w[y.index[0]:].abs().sum(axis=1).mean()), 2), yearly(y))
    pd.to_pickle((q.astype("float32"), {g: b.astype("float32") for g, b in B.items()}, r, cost), D / "west3.pkl")
