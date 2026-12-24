"""Crop signals from weekly flows: inspections (1983 on), export sales by buyer (1999 on), vessels, barges, basis. sig(): name -> daily forecast by market."""
from lib import *
CROP = ["CORN", "SOYBEAN", "WHEAT", "REDWHEAT"]
GR = {"CORN": "CORN", "SOYBEANS": "SOYBEAN", "WHEAT": "WHEAT", "SORGHUM": "SORGHUM"}
def flows(x, col, by):
    """date x buyer matrix on a full weekly grid."""
    return weekly(x.pivot_table(index="date", columns=by, values=col, aggfunc="sum")).fillna(0)
def feats(tot, base, pre, ns=(4, 13, 26, 52)):
    """Flow over n weeks against the same weeks of the five years before, over the usual weekly size."""
    return {f"{pre} {n}w": anom(tot.rolling(n, min_periods=max(1, int(.9 * n))).mean()) / base for n in ns}
def usual(t): return t.shift(1).rolling(260, min_periods=150).mean()
def buyers(M, pre):
    """Breadth and newness of the buyers. M: date x buyer."""
    o = {}; b13 = (M.rolling(13).sum() > 0).sum(axis=1).astype(float); b4 = (M.rolling(4).sum() > 0).sum(axis=1).astype(float)
    o[f"{pre} buyers 4w"] = anom(b4) / b4.shift(1).rolling(260, min_periods=150).mean(); o[f"{pre} buyers 13w"] = anom(b13) / b13.shift(1).rolling(260, min_periods=150).mean()
    r13 = M.clip(lower=0).rolling(13).sum(); seen = M.clip(lower=0).rolling(156, min_periods=100).sum().shift(13)
    new = r13.where(seen.fillna(0) <= 0, 0).sum(axis=1); new[:160] = np.nan; o[f"{pre} new buyers 13w"] = anom(new) / usual(M.sum(axis=1)) / 13
    sh = (r13.div(r13.sum(axis=1).replace(0, np.nan), axis=0) ** 2).sum(axis=1).replace(0, np.nan); o[f"{pre} spread of buyers 13w"] = -anom(sh)
    return o
def china(M, pre, base):
    c = [k for k in M if str(k).upper().startswith("CHINA") and "TAIW" not in str(k).upper()]; C = M[c].sum(axis=1); X = M.drop(columns=c).sum(axis=1)
    return feats(C, base, f"{pre} China", (4, 13, 26)) | feats(X, base, f"{pre} not China", (4, 13, 26))
SHUT = (("2013-09-26", "2013-10-24", "2013-11-01"), ("2018-12-20", "2019-02-14", "2019-02-25"), ("2025-09-25", "2025-12-18", "2026-01-05"))   # reports held back by a shutdown came later
def late(s, lag):
    """Same series on the day it could be read, less the lag that daily() adds again."""
    s = s.copy(); ix = pd.Series(pd.DatetimeIndex(s.index).astype("datetime64[ns]"))
    for a, b, c in SHUT: ix = ix.where(~((ix >= a) & (ix <= b)), pd.Timestamp(c) - pd.Timedelta(days=lag))
    s.index = pd.DatetimeIndex(ix); return s
def collect(F, i, d, lag):
    for k, s in d.items(): F.setdefault(k, {})[i] = unit(daily(s, lag))
def inspections(F, lag=12):      # the first print is 4% short in the middle case and 29% in the worst twentieth (firstprint.py); a week later 0.2%, so the newest week is left out
    x = pd.read_parquet(D / "insp.parquet"); x["mt"] = x.mt.astype(float); x["m"] = x.grain.map(GR); x = x.dropna(subset=["m"]); W = x.grain == "WHEAT"
    x.loc[W & (x["class"] == "HRW"), "m"] = "REDWHEAT"; x.loc[W & ~x["class"].isin(["HRW", "SRW"]), "m"] = "OTHERWHEAT"; aw = x[W].copy()
    for i in CROP:
        M = flows(x[x.m == i], "mt", "destination"); T = M.sum(axis=1); b = usual(T); d = feats(T, b, "insp") | buyers(M, "insp") | china(M, "insp", b)
        if i in ("WHEAT", "REDWHEAT"): A = flows(aw, "mt", "destination").sum(axis=1); d |= feats(A, usual(A), "insp all wheat", (13, 26))
        if i == "CORN": A = flows(x[x.m.isin(["CORN", "SORGHUM"])], "mt", "destination").sum(axis=1); d |= feats(A, usual(A), "insp corn+sorghum", (13, 26))
        p = x[(x.m == i) & x.port.astype(str).str.upper().str.contains("MISS|GULF|TEX|NEW ORL|LOUIS")]; q = x[(x.m == i) & x.port.astype(str).str.upper().str.contains("COLUM|PUGET|OREG|WASH|PACIF")]
        for nm, z in (("Gulf", p), ("Pacific", q)):
            if len(z) > 500: t = flows(z, "mt", "destination").sum(axis=1).reindex(T.index).fillna(0); d |= feats(t, b, f"insp {nm}", (13,))
        d = {k: late(v, lag) for k, v in d.items()}; collect(F, i, d, lag)
def sales(F, lag=8):
    s = pd.read_parquet(D / "sales.parquet"); s["m"] = s.commodity.map({"Corn": "CORN", "Soybeans": "SOYBEAN", "Wheat": "WHEAT"})
    s["net"] = s.netsalescmy.fillna(0) + s.netsalesnmy.fillna(0); s["owed"] = s.outsalescmy.fillna(0) + s.outsalesnmy.fillna(0); s["cancel"] = s.netsalescmy.fillna(0) - s.grosalescmy.fillna(0)
    for i in ("CORN", "SOYBEAN", "WHEAT"):
        z = s[s.m == i]; N, X, O = (flows(z, c, "country") for c in ("net", "wkexportscmy", "owed")); b = usual(X.sum(axis=1)); n, e, o = N.sum(axis=1), X.sum(axis=1), O.sum(axis=1)
        unk = [k for k in N if "UNKNOWN" in str(k).upper()]; o_un = O[unk].sum(axis=1)
        d = feats(n, b, "sales") | feats(e, b, "shipped") | {"owed": anom(o) / b, "owed 4w change": anom(o).diff(4) / b, "owed 13w change": anom(o).diff(13) / b, "sold and shipped log": anom(np.log((o + e.rolling(26).sum()).clip(lower=1)))}
        d |= china(N, "sales", b) | buyers(N.drop(columns=unk), "sales") | feats(N[unk].sum(axis=1), b, "sales unknown", (4, 13)) | {"owed unknown": anom(o_un) / b, "owed known": anom(o - o_un) / b}
        d |= feats(flows(z, "cancel", "country").sum(axis=1), b, "fewer cancels", (4, 13))
        c = [k for k in O if str(k).upper().startswith("CHINA")]; d["owed China"] = anom(O[c].sum(axis=1)) / b; d["owed not China"] = anom(o - O[c].sum(axis=1)) / b
        d = {k: late(v, lag) for k, v in d.items()}; collect(F, i, d, lag)
        if i == "WHEAT": collect(F, "REDWHEAT", d, lag)
def logistics(F):
    """Vessels waiting, barge freight, barge tons, rail car premiums: the same reading for every crop that uses them."""
    v = pd.read_parquet(D / "vessel.parquet"); v["port"] = v.port.astype(str); L = {}
    for p, z in v.groupby("port"):
        if len(z) < 700: continue
        z = z.set_index("date").sort_index(); z = z[~z.index.duplicated()]; z.index = z.index - pd.to_timedelta((z.index.dayofweek - 3) % 7, "D"); z = weekly(z[~z.index.duplicated(keep="last")].drop(columns="port").astype(float)).ffill(limit=2)
        for c in z: t = z[c].rolling(4, min_periods=3).mean(); L[f"ships {p[:8]} {c} 4w"] = (np.log(t.clip(lower=1)) - np.log(t.clip(lower=1)).shift(1).rolling(208, min_periods=150).mean(), 9)
    b = pd.read_parquet(D / "barge_rate.parquet"); c = [k for k in b if k not in ("week", "month", "year", "date", "location")][0]
    P = b.pivot_table(index="date", columns="location", values=c); P.index = P.index - pd.to_timedelta((P.index.dayofweek - 1) % 7, "D"); m = weekly(np.log(P[~P.index.duplicated()].astype(float)).mean(axis=1)).ffill(limit=3)
    L["barge rate against season"] = (anom(m), 4); L["barge rate 4w change"] = (m.diff(4) - (m.diff(4) - anom(m.diff(4))), 4); L["barge rate 13w change"] = (anom(m.diff(13)), 4)
    u = pd.read_parquet(D / "nola.parquet").set_index("date").unloads.astype(float); u = weekly(u[~u.index.duplicated()]).ffill(limit=2)
    for n in (4, 13): L[f"barge unloads {n}w"] = (anom(np.log(u.rolling(n).mean())), 6)
    r = pd.read_parquet(D / "railcar_bid.parquet"); r = r[r.near_month.astype(str).str.lower() == "true"]; q = r.groupby("date").bid.mean(); q.index = q.index - pd.to_timedelta((q.index.dayofweek - 3) % 7, "D"); q = weekly(q.groupby(level=0).mean()).ffill(limit=3)
    for n in (4, 13): L[f"railcar premium {n}w"] = (anom(q.rolling(n).mean()), 8)
    for k, (s, lag) in L.items():
        f = unit(daily(s, lag))
        for i in CROP: F.setdefault(k, {})[i] = f
    t = pd.read_parquet(D / "barge_tons.parquet"); mp = {"Corn": ["CORN"], "Soybeans": ["SOYBEAN"], "Wheat": ["WHEAT", "REDWHEAT"]}
    lk = t.lock.astype(str).str.contains("27|Ohio 5|Olmsted|Ark", regex=True)      # the last locks before the Gulf, so nothing counts twice
    for cm, ii in mp.items():
        a = t[(t.commodity == cm) & lk].groupby("date").tons.sum().astype(float)
        if len(a) < 500: continue
        a = weekly(a); d = feats(a, usual(a), "barge tons", (4, 13))
        for i in ii: collect(F, i, d, 6)
def sig():
    F = {}; inspections(F); sales(F); logistics(F); F = {k: pd.DataFrame(v) for k, v in F.items()}
    grp = lambda p: [k for k in F if k.startswith(p) and k.split()[-1] in ("4w", "13w", "26w", "52w") and len(k.split()) == 2]
    mean = lambda ks: unit(sum(F[k].fillna(0) for k in ks).where(F[ks[-1]].notna()) / len(ks))
    F["blend insp"] = mean(grp("insp")); F["blend sales"] = mean(grp("sales")); F["blend shipped"] = mean(grp("shipped")); F["blend owed"] = mean(["owed", "owed 4w change", "owed 13w change", "sold and shipped log"])
    F["blend all sales"] = mean(grp("sales") + grp("shipped") + ["owed", "owed 4w change", "owed 13w change", "sold and shipped log"])
    return F
if __name__ == "__main__":
    F = sig(); print(len(F), "signals")
    for k, f in F.items(): test("crop", k, f)
    f = F["blend insp"]; print("FROZEN transfer of round 20's rule to inspections, never seen before 1994:", {a: round(sr(live(run(size(f)))[a:b]), 2) for a, b in (("1990", "1993"), ("1994", "2009"), ("2010", "2026"), ("2023", "2026"))})
    pd.to_pickle({k: v.astype("float32") for k, v in F.items()}, D / "crops.pkl")
