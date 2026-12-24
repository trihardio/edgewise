"""The lab's own scores in my simulator, one repair at a time. -> data/attack.npz, corrected returns"""
from book import *; import duckdb
LD = Path("../filing_drift_2/data"); UF = Path("../../round20/us_fundamentals")
e = np.load(LD / "ev_qo.npz"); GR = np.load(LD / "sc_qo_full3.npz")["grand"].astype("f8"); L = {k: e[k] for k in ("a", "a0", "j", "mc", "px", "hs", "opn", "g0")}
q = np.load("data/ev.npz"); iwm, spy = q["iwm"], q["spy"]; lab = lambda f: pd.read_csv(f"../filing_drift_2/{f}")
P, O, DV = (np.load(R19 / f"{k}.npy", mmap_mode="r") for k in ("P", "O", "DV"))
def tab(L, g, volume=True, wait=3):
    """fill day, open/close or nan, usable"""
    s = L["a"].astype(int) + 1; j = L["j"].astype(int); real = lambda s: np.isfinite(P[s, j]) & ~((DV[s, j] == 0) & (SRC[j] == 1) & volume)
    i = np.full(len(s), -1); eo = np.full(len(s), np.nan)
    for b in range(wait, -1, -1): t = np.minimum(s + b, T - 1); ok = real(t) & (s + b < T); i = np.where(ok, t, i); eo = np.where(ok, np.where((b == 0) & L["opn"], 1 / np.maximum(L["g0"], 1e-9), np.nan), eo)
    return i, eo
def go(tag, L, g, fill=None, cost=1., oc=1., keep=None, volume=True, C=None, R_=None):
    i, eo = fill if fill else tab(L, g, volume); hs = L["hs"].astype("f8"); base = (L["px"] >= 2) & (hs < .015) & (i >= 0) & np.isfinite(g); base = base if keep is None else base & keep
    if oc != 1: eo = eo * (1 + (oc - 1) * hs)                      # a dearer opening price
    M, I, TR = grid(R, L["j"].astype(int), i, eo, g, (hs + .0005) * cost, L["mc"], base); C = C or pick(M); r = chain(M, C); inv = np.zeros(T)
    for Y in C: inv[yr == Y] = I[C[Y]][:, yr == Y].mean(0)
    k5 = np.argsort(-(M[:, yr == 2014].mean(1) / M[:, yr == 2014].std(1)))[:5]; r0 = r.copy()
    r0[yr == 2015], inv[yr == 2015] = M[k5][:, yr == 2015].mean(0), I[k5][:, yr == 2015].mean(0); show(tag, r); return r, inv, r0, M, C, TR
def autumn(L, g):
    """reports of October to December 2026 with round 20's live scores; clock from my own table"""
    z = np.load(UF / "data_live/evt2.npz"); gl = np.load(UF / "data_live/live_grand.npy"); a, j = z["a"].astype(int), z["j"].astype(int); k = np.flatnonzero((a > int(L["a0"].max())) & np.isfinite(gl) & (a + 1 < T))
    A = np.load("../../round20/review_us_fundamentals/data/evL_a.npz", allow_pickle=True); w = A["ta"] > 1790000000; d = pd.DataFrame({"ck": A["ck"][w], "t": pd.to_datetime(A["ta"][w], unit="s", utc=True).tz_convert("America/New_York").tz_localize(None)}); by = {c: x.t.values for c, x in d.groupby("ck")}
    n = {c: [] for c in ("a", "a0", "j", "mc", "px", "hs", "opn", "g0")}; G = []; miss = 0
    for x in k:
        t = [t for t in by.get(int(ciks[j[x]]), []) if 0 <= (days[a[x]] - t.astype("datetime64[D]")).astype(int) <= 4]
        if not t: miss += 1; continue
        t = pd.Timestamp(t[0]); s = int(np.searchsorted(days, np.datetime64(t.date()))); ses = days[s] == np.datetime64(t.date()); m = t.hour * 60 + t.minute; same = ses and m < 925; f = s if same or not ses else s + 1; op = not same or m + 30 <= 570; o = O[f, j[x]] if f < T else np.nan
        if f >= T: continue
        op = bool(op and np.isfinite(o) and .5 < o < 2 and SRC[j[x]] == 1)
        for c, v in dict(a=f - 1, a0=a[x], j=j[x], mc=z["mc"][x], px=z["px"][x], hs=z["hsc"][x], opn=op, g0=1 / o if op else 1.).items(): n[c].append(v)
        G.append(gl[x])
    print("autumn rows", len(G), "without a clock", miss, "over .98 in $50-300m", int(((np.array(G) > .98) & (np.array(n["mc"]) >= 5e7) & (np.array(n["mc"]) < 3e8)).sum())); return {c: np.r_[L[c], np.array(n[c])] for c in n}, np.r_[g, G]
R = panel()
if __name__ == "__main__":
    for f in ("returns_fast.csv", "returns_fast_hedged.csv"):
        c = lab(f); r = pd.Series(c.iloc[:, -1].values, pd.to_datetime(c.iloc[:, 0])).reindex(pd.to_datetime(days)).fillna(0).values; show("lab file " + f, r); globals()["f_" + ("h" if "hedged" in f else "p")] = r
    a = go("A lab scores and fills, my simulator", L, GR, volume=False); m = yr >= 2016; print("   correlation with the lab's file", np.corrcoef(a[0][m], f_p[m])[0, 1].round(4))
    b = go("B a row without volume is no print", L, GR); print("   picks>.97 without real print on the day", ((tab(L, GR)[0] != L["a"] + 1) & (GR > .97) & (L["mc"] >= 5e7) & (L["mc"] < 2e9) & (L["px"] >= 2) & (L["hs"] < .015) & (yr[np.minimum(L["a"].astype(int), T - 1)] >= 2016)).sum())
    L2, G2 = autumn(L, GR); c = go("C with the autumn 2026 season", L2, G2)
    h, HC, B = hedge_chain(c[2], c[1], iwm, spy); show("C hedged", h); print({Y: HN[k] for Y, k in HC.items()})
    for k in range(1, 11): show("   " + HN[k], B[k])
    show("C 2x costs", go("  (2x)", L2, G2, cost=2.)[0]); go("C two half-spreads at the open", L2, G2, oc=2.)
    dv = np.array([np.nanmean(DV[max(x - 19, 0):x + 1, y]) if np.isfinite(DV[max(x - 19, 0):x + 1, y]).any() else 0 for x, y in zip(L2["a"].astype(int), L2["j"].astype(int))]); go("C over $250k a day", L2, G2, keep=dv >= 2.5e5); go("C over $1m a day", L2, G2, keep=dv >= 1e6)
    L3 = dict(L2); L3["opn"] = np.zeros(len(G2), bool); go("C first close, never the open", L3, G2)
    np.savez("data/attack.npz", r=c[0], inv=c[1], r0=c[2], h=h, M=c[3], B=B, dv=dv, **{"L_" + k: v for k, v in L2.items()}, G=G2)
    pd.DataFrame({"date": days[m], "ret": c[0][m]}).to_csv("returns_fast_corrected.csv", index=False); pd.DataFrame({"date": days[m], "ret": h[m]}).to_csv("returns_fast_hedged_corrected.csv", index=False)
