"""Many weak rules together: every logged version of every new-fact family, weights set each January from earlier years only. Four procedures, then the procedure itself chosen each January."""
import re, sys, numpy as np, pandas as pd, base as B, net
BET = dict(fx="fx_macro_xs fx_macro_slow fx_policy2 fx_carryhike_stress fx_tot", gas="ng_fund ng_comp gas_gfs ng_instr ng_money", crops="crop_drought crop_weather enso weather_premium wasde_table river", ship="shipping bdry_trend", oil="petroleum", rates="central_bank country_etf", rupiah="idr", usda="wasde_day usda_day")
FAM = {f: k for k, v in BET.items() for f in v.split()}; SKIP = ("price_trend", "always", "rolling", "spot_moves", "2x_costs", "no_carry")      # controls and copies, not new facts
def load(d):
    o = {}
    for p in sorted((net.D / d).glob("*.parquet")):
        f = max((x for x in FAM if p.stem.startswith(x + "_")), key=len, default=None)
        if f and not any(s in p.stem for s in SKIP): o[(FAM[f], p.stem)] = pd.read_parquet(p).ret
    return pd.DataFrame(o)
def run(Y, Yn=None, start=2004):
    """Y chooses (1x costs); Yn earns (1x or 2x costs). Each version is scaled by its own trailing vol, known two days before."""
    Yn = Y if Yn is None else Yn.reindex(columns=Y.columns); days = Y.index; v = np.sqrt((Y ** 2).ewm(halflife=120, min_periods=120).mean()); v = v.where(v > .3 * v.expanding(250).median()); sc = (.01 / v).shift(2)
    N, C = (Yn * sc).clip(-.15, .15), (Y * sc).clip(-.15, .15); yr = days.year; out, W = {}, {}
    for a in range(start, 2027):
        past = C[yr < a]; n = past.count(); past = past.loc[:, n >= 700]; s = past.mean() / past.std() * np.sqrt(252); t = N[yr == a]; bets = sorted({c[0] for c in past}); day = {k: {} for k in ("all", "positive", "best third", "best one")}; prv = {k: {} for k in day}
        for k in bets:
            sk = s[[c for c in s.index if c[0] == k]]; sel = {"all": sk.index, "positive": sk[sk > 0].index, "best third": sk[sk > 0].nlargest(max(1, len(sk) // 3)).index, "best one": sk[sk > 0].nlargest(1).index}
            for q, ix in sel.items():
                if len(ix) == 0: continue
                g = past[ix].mean(axis=1); vv = g.std(); day[q][k] = t[ix].mean(axis=1) / vv * .01; prv[q][k] = g / vv * .01
        for q in day:
            D, H = pd.DataFrame(day[q]).fillna(0), pd.DataFrame(prv[q]); out.setdefault(q, []).append(D.mean(axis=1)); hs = H.mean() / H.std() * np.sqrt(252); ny = H.count() / 252; w = (hs * ny / (ny + 8)).clip(lower=0); w = w / w.sum() if w.sum() > 0 else w * 0
            out.setdefault(q + ", weight by Sharpe", []).append((D * w).sum(axis=1)); W[q, a] = w.round(2).to_dict()
    return pd.DataFrame({k: pd.concat(v) for k, v in out.items()}), W
def meta(O, start=2008):
    r = []; pick = {}
    for a in range(start, 2027): p = O[O.index.year < a]; b = (p.mean() / p.std()).idxmax(); pick[a] = b; r.append(O[O.index.year == a][b])
    return pd.concat(r), pick
def lever(y, tgt=.10): v = np.sqrt((y ** 2).ewm(halflife=60, min_periods=60).mean() * 252); return y * (tgt / v).shift(2).clip(upper=60).fillna(0)
if __name__ == "__main__":
    Y = load("Y"); Y = Y[Y.index.dayofweek < 5]["1996":]; Y2 = load("Y2").reindex(Y.index); print(Y.shape, Y2.shape, "missing at 2x", len(set(Y) - set(Y2)), pd.Series([c[0] for c in Y]).value_counts().to_dict())
    O, W = run(Y); O2, _ = run(Y, Y2.reindex(columns=Y.columns)); f = lambda y: [B.sr(y), B.sr(y[:"2009"]), B.sr(y["2010":"2017"]), B.sr(y["2018":]), B.sr(y["2023":])]
    print(pd.DataFrame({k: f(O[k]) + [B.sr(O2[k])] for k in O}, index="chain 04-09 10-17 18-26 23-26 2xcost".split()).round(2).T.to_string())
    m, pick = meta(O); m2 = pd.concat([O2.loc[O2.index.year == a, p] for a, p in pick.items()]); print("procedure picked", pick); print("meta chain", np.round(f(m), 2), "2x", round(B.sr(m2), 2)); print("bet weights, best third", {a: W["best third", a] for a in (2008, 2014, 2020, 2026)})
    L = lever(m)["2008":]; e = (1 + L).cumprod(); print("at 10% vol: CAGR", round(100 * (e.iloc[-1] ** (252 / len(L)) - 1), 1), "DD", round(100 * (e / e.cummax() - 1).min(), 1), (100 * ((1 + L).groupby(L.index.year).prod() - 1)).round(1).to_dict())
    # each bet alone, same machinery
    r = {}
    for k in sorted({c[0] for c in Y}): o, _ = run(Y.loc[:, [k]], start=2004); r[k] = f(o["positive"])
    print(pd.DataFrame(r, index="chain 04-09 10-17 18-26 23-26".split()).round(2).T.to_string()); O.to_parquet(net.D / "mix.parquet"); m.rename("ret").to_frame().to_parquet(net.D / "mix_meta.parquet")
