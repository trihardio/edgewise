"""Weekly flows outside crops, onto futures and share baskets. Each block prints one line a version and logs it."""
from lib import *
import re, json
PX = pd.read_parquet(D / "px.parquet"); PX.index = PX.index.astype("datetime64[ns]"); C = PX[[c for c in PX if c.endswith("|Close")]]; C.columns = [c.split("|")[0] for c in C]
C = C.reindex(DAYS.union(C.index)).sort_index(); RS = C.pct_change(fill_method=None).where(C.notna()).clip(-.6, 1.5); RS = RS.loc["1995":]; SD = RS.index[RS.SPY.notna()]; RS = RS.loc[SD]
def basket(names, hedge="SPY"):
    """Equal weight of the names that traded, less the index by trailing beta. One unit costs 0.08% a side on both legs and 1% a year borrow."""
    n = [x for x in names if x in RS]; b = RS[n].mean(axis=1).where(RS[n].notna().sum(axis=1) >= min(2, len(n))); m = RS[hedge]
    beta = (b.rolling(250, min_periods=120).cov(m) / m.rolling(250, min_periods=120).var()).shift(1).clip(0, 2.5); return b - beta * m
def st(fam, ver, s, lag, names, sign=1):
    """s: weekly anomaly; positive = good for the basket when sign is 1."""
    r = basket(names).rename("x").to_frame(); f = sign * unit(daily(s, lag, days=SD)); W = size(f.rename("x").to_frame(), ret=r); one = pd.DataFrame(.0016, SD, ["x"])
    return test(fam, ver, f.rename("x").to_frame(), ret=r, cost=one, hold=pd.DataFrame(.01 / 252, SD, ["x"]))
def fu(fam, ver, s, lag, signs): f = unit(daily(s, lag)); return test(fam, ver, pd.DataFrame({k: v * f for k, v in signs.items()}))
def ethanol():
    e = pd.read_parquet(D / "eth.parquet"); t = weekly(e[~e.region.str.contains("U.S|US|Total", regex=True)].groupby("date").gallons.sum().astype(float)); a = anom(np.log(t)); print("ethanol", t.index[0], len(t), t.isna().sum(), (t.iloc[[0, -1]] / 42e6).round(1).tolist())
    for nm, s in (("level", a), ("4w change", a.diff(4)), ("13w change", a.diff(13))):
        fu("ethanol stocks", f"tight, corn, {nm}", -s, 6, {"CORN": 1}); fu("ethanol stocks", f"tight, gasoline, {nm}", -s, 6, {"GASOILINE": 1}); st("ethanol stocks", f"tight, producers, {nm}", -s, 6, ["GPRE", "REX", "ALTO"])
def reefer():
    r = pd.read_parquet(D / "reefer.parquet"); r = r[(r.rpm > .2) & (r.rpm < 20)]; r["lane"] = r.region.astype(str) + r.origin.astype(str) + r.destination.astype(str) + r.commodity.astype(str)
    p = np.log(r.groupby(["date", "lane"]).rpm.mean().unstack()); p.index = p.index - pd.to_timedelta((p.index.dayofweek - 1) % 7, "D"); p = p.groupby(level=0).mean(); p = p.reindex(pd.date_range(p.index[0], p.index[-1], freq="7D"))
    ix = p.diff().clip(-.5, .5).mean(axis=1).fillna(0).cumsum(); yy = p.sub(p.shift(52)).mean(axis=1); av = r.groupby("date").availability.mean(); av.index = av.index - pd.to_timedelta((av.index.dayofweek - 1) % 7, "D"); av = weekly(av.groupby(level=0).mean())
    dz = pd.read_parquet(D / "diesel.parquet"); dz = weekly(np.log(dz[dz.region == "US"].set_index("date").diesel_price)); dz.index = dz.index + pd.Timedelta(days=1); dz = dz.reindex(p.index, method="ffill"); yf = yy - .35 * dz.diff(52)
    print("reefer lanes", p.notna().sum(axis=1).iloc[::150].tolist(), "yoy", yy.iloc[::52].round(2).tolist())
    TR = ["KNX", "WERN", "HTLD", "JBHT", "MRTN", "CVLG", "USAK", "SNDR", "ODFL", "LSTR", "ARCB", "SAIA"]; TL = ["KNX", "WERN", "HTLD", "MRTN", "CVLG", "USAK", "SNDR"]
    for nm, s in (("rate yoy", yy), ("rate yoy less fuel", yf), ("rate 4w", yy.diff(4)), ("rate 13w", yy.diff(13)), ("shortage", av), ("shortage 13w change", av.diff(13) - av.diff(13).shift(52)), ("shortage against season", anom(av))):
        s = s - s.rolling(156, min_periods=52).mean() if nm in ("rate yoy", "rate yoy less fuel", "shortage") else s
        st("reefer trucks", f"truckload, {nm}", s, 4, TL); st("reefer trucks", f"food makers fall, {nm}", s, 4, ["TSN", "HRL", "PPC", "CALM"], -1)
    s = anom(dz.diff(13)); st("diesel", "truckload fall on 13w rise", s, 1, TL, -1)
def rail():
    c = pd.read_parquet(D / "rail_load.parquet"); c = c[c.type == "Originated"]; c["wk"] = c.date - pd.to_timedelta((c.date.dt.dayofweek + 1) % 7, "D"); T = c.pivot_table(index="wk", columns="commodity", values="carloads", aggfunc="sum").astype(float); T = T.reindex(pd.date_range(T.index[0], T.index[-1], freq="7D")); T["All"] = T.sum(axis=1)
    RR = ["UNP", "CSX", "NSC", "CP", "CNI"]; steel = ["NUE", "STLD", "X", "CLF", "RS", "CMC"]; coal = ["BTU", "ARCH", "HCC", "AMR", "CEIX"]; lk = {k: [m for m in T if k.lower() in m.lower()] for k in ("coal", "petrol", "metals", "iron", "motor", "fertil", "chem", "grain unit", "contain", "lumber", "crushed")}
    print("rail", T.index[0], {k: v for k, v in lk.items()})
    y = {k: np.log(T[v].sum(axis=1).rolling(4).mean()).diff(52) for k, v in lk.items()} | {"All": np.log(T.All.rolling(4).mean()).diff(52)}
    for k, b in (("All", RR), ("coal", RR), ("contain", RR), ("coal", coal), ("metals", steel), ("iron", steel), ("fertil", ["CF", "MOS", "NTR", "IPI"]), ("chem", RR)):
        s = y[k]
        for nm, z in (("growth", s - s.rolling(104, min_periods=40).mean()), ("growth 13w change", s.diff(13))): st("rail loads", f"{k} to {b[0]} basket, {nm}", z, 11, b)
    for k, m in (("coal", "GAS_US"), ("petrol", "CRUDE_W"), ("metals", "COPPER"), ("grain unit", "CORN"), ("All", "CRUDE_W"), ("All", "COPPER")): fu("rail loads", f"{k} to {m}, growth 13w change", y[k].diff(13), 11, {m: 1})
def basis():
    """Cash bids at the port and in the country against the future: a dear cash market means the crop is wanted now."""
    s = pd.read_parquet(D / "spread.parquet"); num = [c for c in s if "price" in c or "spread" in c]; print("spread", num, s.commodity.unique()); col = [c for c in num if "spread" in c][0]
    mp = {"Corn": ["CORN"], "Soybean": ["SOYBEAN"], "Soybeans": ["SOYBEAN"], "Hard Red Winter Wheat": ["REDWHEAT"], "Soft Red Winter Wheat": ["WHEAT"], "Wheat": ["WHEAT", "REDWHEAT"]}; F = {}
    for cm, z in s.groupby("commodity"):
        ii = mp.get(str(cm)); 
        if ii is None: print("no map", cm); continue
        z = z.assign(d=z.date - pd.to_timedelta((z.date.dt.dayofweek - 4) % 7, "D")); P = z.pivot_table(index="d", columns="origin_destination", values=col).astype(float); P = P.reindex(pd.date_range(P.index[0], P.index[-1], freq="7D"))
        v = P.sub(P.rolling(156, min_periods=52).mean()).mean(axis=1)
        for nm, q in (("port over farm, level", anom(v.rolling(4).mean())), ("port over farm, 13w change", v.diff(13))): 
            for i in ii: F.setdefault(nm, {})[i] = unit(daily(q, 7))
    for k, f in F.items(): test("basis", k, pd.DataFrame(f))
    g = pd.read_parquet(D / "grain_px.parquet"); g["d"] = g.date - pd.to_timedelta((g.date.dt.dayofweek - 4) % 7, "D"); lv = {}
    for i, (cm, h) in {"CORN": ("Corn", "corn"), "SOYBEAN": ("Soybean", "soy")}.items():
        z = g[g.commodity.astype(str).str.startswith(cm)]; P = np.log(z.pivot_table(index="d", columns=["market_type", "market_name"], values="bid").astype(float).clip(lower=.5)); P = P.reindex(pd.date_range(P.index[0], P.index[-1], freq="7D")); print(cm, P.shape, P.notna().mean().round(2).to_dict() if P.shape[1] < 14 else "")
        m = [c for c in P if "utur" in str(c)]; cash = P.drop(columns=m)
        fut = R0.reindex(DAYS)[i].fillna(0).add(1).cumprod().pipe(np.log); dc = cash.diff().mean(axis=1); df = fut.reindex(cash.index, method="ffill").diff(); b = (dc - df).clip(-.2, .2)      # cash change less future change: the basis
        for n in (4, 13, 26): lv.setdefault(f"cash beats future {n}w", {})[i] = unit(daily(anom(b.rolling(n).sum()), 7))
    for k, f in lv.items(): test("basis", k, pd.DataFrame(f))
if __name__ == "__main__":
    for fn in sys.argv[1:] or ("ethanol", "reefer", "rail", "basis"):
        try: globals()[fn]()
        except Exception as e: import traceback; print(fn, "FAILED"); traceback.print_exc(limit=3)
