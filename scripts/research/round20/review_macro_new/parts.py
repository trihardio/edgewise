"""Gas tightness and share leads, reviewer's version."""
from book import *
Y = pd.read_parquet(LD / "yf.parquet"); Y.index = pd.to_datetime(Y.index).astype("datetime64[ns]")
C = Y[[c for c in Y if c.endswith("|Close")]].rename(columns=lambda c: c.split("|")[0]); C = C[~C.index.duplicated()]
def sret(names): 
    r = C[names].pct_change(fill_method=None); return r.where(r.abs() < .6).reindex(DAYS)
US = ["EQT", "AR", "RRC", "CNX", "EXE"]; CA = ["TOU.TO", "BIR.TO", "PEY.TO", "AAV.TO", "POU.TO"]; COAL = ["BTU", "AMR", "HCC", "ARLP"]; PIPE = ["KMI", "WMB", "OKE", "TRGP"]; USER = ["CF", "LYB", "OLN", "WLK"]
BASK = {"us": (US, "SPY"), "ca": (CA, "XIC.TO"), "coal": (COAL, "SPY"), "pipe": (PIPE, "SPY"), "user": (USER, "SPY"), "util": (["XLU"], "SPY")}
def baskets():
    out = {}
    for k, (n, ix) in BASK.items():
        b = sret(n).mean(axis=1); x = sret([ix])[ix]
        beta = (b.rolling(250, min_periods=120).cov(x) / x.rolling(250, min_periods=120).var()).clip(-1, 3)
        out[k] = (b, x, beta)
    return out
def gas_signals(rel=6):
    s = pd.read_parquet(LD / "ngs.parquet")["9"]; s.index = pd.to_datetime(s.index).astype("datetime64[ns]"); s = s.reindex(pd.date_range(s.index[0], s.index[-1], freq="7D")).interpolate(limit=2)
    d = pd.read_parquet(LD / "cpc_dd.parquet"); d["day"] = pd.to_datetime(d.day).astype("datetime64[ns]")
    h = d[(d.file == "UtilityGas.Heating") & (d.region == "CONUS")].set_index("day").v.astype(float); c = d[(d.file == "Population.Cooling") & (d.region == "CONUS")].set_index("day").v.astype(float)
    wk = lambda x: x.rolling(7).sum().reindex(s.index)
    X = pd.DataFrame({"h": wk(h), "c": wk(c)}); w = s.index.isocalendar().week.to_numpy() * 2 * np.pi / 52.18
    for j in (1, 2): X[f"s{j}"], X[f"k{j}"] = np.sin(j * w), np.cos(j * w)
    X["one"] = 1.0; y = s.diff(); A = X.to_numpy(float); b = y.to_numpy(float); res = np.full(len(y), np.nan)
    ok = np.isfinite(A).all(1) & np.isfinite(b)
    for t in range(104, len(y)):
        i = np.arange(max(0, t - 260), t); i = i[ok[i]]
        if ok[t]: res[t] = b[t] - A[t] @ np.linalg.lstsq(A[i], b[i], rcond=None)[0]
    res = pd.Series(res, s.index); F = {f"tight{n}": -res.rolling(n).mean() for n in (1, 4, 8, 13, 26)}
    norm = lambda v: v - pd.concat([v.shift(52 * a + q) for a in range(1, 6) for q in range(-2, 3)], axis=1).pipe(lambda z: z.mean(axis=1).where(z.notna().sum(axis=1) >= 10))
    F["lvl"] = -norm(s); F["lvl4"] = -norm(s).diff(4); F["lvl13"] = -norm(s).diff(13); F["ltight"] = -norm(np.log(s))
    dd = X.h + X.c
    for n in (1, 4, 8, 13): F[f"dd{n}"] = norm(dd).rolling(n).mean()
    F["b_tight"] = sum(F[f"tight{n}"] / F[f"tight{n}"].abs().expanding(26).mean() for n in (1, 4, 8, 13, 26)); F["b_lvl"] = sum(F[k] / F[k].abs().expanding(26).mean() for k in ("lvl", "lvl4", "lvl13", "ltight"))
    F["b_all"] = F["b_tight"] / 5 + F["b_lvl"] / 4
    return {k: unit(daily(v.dropna(), rel, 12), 500) for k, v in F.items()}
DRV = {"dry": ["SBLK", "GNK", "DSX", "PANL", "SB", "NMM"], "oil": ["XOP", "XLE"], "gas": ["EQT", "RRC", "CNX", "AR", "FCG"], "cop": ["FCX", "SCCO", "TECK"], "gold": ["NEM", "AEM", "GDX"], "farm": ["DE", "MOS", "CF", "NTR", "ADM", "BG", "AGCO"], "spy": ["SPY"]}
TGT = {"oil": ["CRUDE_W", "BRENT-LAST", "GASOILINE", "HEATOIL", "GASOIL"], "gas": ["GAS_US"], "cop": ["COPPER"], "prec": ["GOLD", "SILVER", "PLAT"], "grain": ["CORN", "SOYBEAN", "WHEAT", "SOYMEAL", "SOYOIL", "REDWHEAT"]}
PAIR = [("dry", "oil"), ("dry", "cop"), ("dry", "grain"), ("oil", "oil"), ("gas", "gas"), ("cop", "cop"), ("gold", "prec"), ("farm", "grain"), ("spy", "cop")]
def leads():
    F = {}
    for a, t in PAIR:
        g = [x for x in TGT[t] if x in R0]; d = sret(DRV[a]).mean(axis=1); own = R0.reindex(DAYS)[g].mean(axis=1)
        d0 = d.fillna(0); beta = (d.rolling(250, min_periods=120).cov(own) / own.rolling(250, min_periods=120).var()).shift(1)
        for n in (10, 21, 63, 126):
            for raw in (1, 0):
                x = (d0 if raw else d0 - beta * own.fillna(0)).rolling(n).sum().where(d.notna().rolling(n).sum() > .8 * n)
                f = unit(x / (d.rolling(120, min_periods=60).std() * np.sqrt(n)), 500); F[f"{a}>{t}|{n}|{'raw' if raw else 'own'}"] = pd.DataFrame({i: f for i in g})
    return F
def gas_legs():
    """Return, cost, hold tables for gas future + share baskets and their index legs."""
    B = baskets(); r = {"GAS_US": R0.reindex(DAYS)["GAS_US"]}; beta = {}
    for k, (b, x, be) in B.items(): r[k] = b; r["SPY" if BASK[k][1] == "SPY" else "XIC"] = x; beta[k] = be
    return pd.DataFrame(r), beta
def gasW(f, inst, legs, beta, risk=.10):
    if inst == "GAS_US": return pd.DataFrame({"GAS_US": (f * risk / vol(legs["GAS_US"])).clip(-5, 5)})
    ix = "XIC" if inst == "ca" else "SPY"; be = beta[inst].shift(1); v = vol(legs[inst] - be * legs[ix]); w = (f * risk / v).clip(-5, 5).where(legs[inst].rolling(20).count() > 10); return pd.DataFrame({inst: w, ix: -w * be})
def legcost(cols):
    c = pd.DataFrame(.0008, DAYS, cols); 
    if "GAS_US" in cols: c["GAS_US"] = futcost(["GAS_US"])[0]["GAS_US"]
    hold = pd.DataFrame(0., DAYS, cols)
    if "GAS_US" in cols: hold["GAS_US"] = c["GAS_US"] * 2 * META.ryr["GAS_US"] / 252
    return c, hold
def runleg(W, legs, k=1., lag=2):
    c, hold = legcost(W.columns); h = W.shift(lag).fillna(0); bor = (-h[[x for x in W if x != "GAS_US"]]).clip(lower=0).sum(axis=1) * .01 / 252
    return (h * legs[W.columns].fillna(0)).sum(axis=1) - k * ((h.diff().abs() * c).sum(axis=1) + (h.abs() * hold).sum(axis=1)) - bor
if __name__ == "__main__":
    S = gas_signals(); legs, beta = gas_legs(); T = {}
    for k, f in S.items(): T[k] = {i: sr(runleg(gasW(f, i, legs, beta).reindex(DAYS).fillna(0), legs)["2015":]) for i in ["GAS_US"] + list(BASK)}
    print(pd.DataFrame(T).T.round(2).to_string()); print(sr(legs.us["2015":]), {k: v.dropna().index[0].year for k, v in S.items()})
    L = leads(); print(pd.Series({k: sr(run(size(f).reindex(DAYS).fillna(0))["2010":]) for k, f in L.items()}).round(2).unstack if 0 else pd.Series({k: sr(run(size(f).reindex(DAYS).fillna(0))["2010":]) for k, f in L.items()}).round(2).to_frame().T.pipe(lambda d: " ".join(f"{a}:{b}" for a, b in d.iloc[0].items())))
