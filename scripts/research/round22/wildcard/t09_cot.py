"""Who holds Nasdaq futures against S&P and Russell futures (CFTC, positions of Tuesday, printed Friday 15:30, traded at Monday's close)."""
from us import *
x = pd.read_parquet(D / "tff.parquet"); x["d"] = pd.to_datetime(x.report_date_as_yyyy_mm_dd); print(x.groupby("contract_market_name").d.agg(["min", "max", "size"]).sort_values("size").tail(14).to_string())
num = [c for c in x.columns if "positions" in c or c.startswith("open_interest")]; x[num] = x[num].apply(pd.to_numeric, errors="coerce")
pick = {"NQ": "20974+", "ES": "13874+", "RTY": "239742"}; Z = {}
for k, c in pick.items():
    g = x[x.cftc_contract_market_code == c].sort_values("d").drop_duplicates("d").set_index("d"); g = g[g.index > "2010-01-01"]; print(k, len(g))
    for who, a in {"asset": "asset_mgr_positions", "lev": "lev_money_positions", "dealer": "dealer_positions"}.items():
        lo = [q for q in g.columns if q.startswith(a + "_long")][0]; sh = [q for q in g.columns if q.startswith(a + "_short")][0]; Z[(k, who)] = (g[lo] - g[sh]) / g.open_interest_all
Z = pd.DataFrame(Z); E = {k: pd.Series(np.log1p(lib.etf(s)), pd.to_datetime(days)).cumsum() for k, s in (("NQ", "QQQ"), ("ES", "SPY"), ("RTY", "IWM"))}
for a, b in (("NQ", "ES"), ("NQ", "RTY"), ("ES", "RTY")):
    sp = E[a] - E[b]
    for who in ("asset", "lev", "dealer"):
        d = (Z[(a, who)] - Z[(b, who)]).dropna()
        for nm, s in {"level": (d - d.rolling(156, min_periods=52).mean()) / d.rolling(156, min_periods=52).std(), "4-week change": d.diff(4) / d.diff(4).rolling(156, min_periods=52).std()}.items():
            s = s.dropna(); o = []
            for dt, v in s.items():
                i = np.searchsorted(sp.index.values, np.datetime64(dt + pd.Timedelta(days=6))); 
                if i + 5 < len(sp): o.append((dt, np.clip(v, -2, 2) * (sp.iloc[i + 5] - sp.iloc[i])))
            o = pd.DataFrame(o, columns=["d", "r"]); y = o.d.dt.year; print(f"{a}-{b} {who} {nm}: weeks {len(o)} sharpe {o.r.mean()/o.r.std()*52**.5:+.2f} to 2017 {o.r[y<2018].mean()/o.r[y<2018].std()*52**.5:+.2f} since {o.r[y>=2018].mean()/o.r[y>=2018].std()*52**.5:+.2f}")
