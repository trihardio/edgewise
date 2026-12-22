"""Independent rebuild of F2 from the raw cached files. Nothing imported from idx_new. Share-based book on a Rp 100m account, 100-share lots."""
import glob, json, pathlib
import numpy as np, pandas as pd
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[3]; RAW = HERE.parent / "idx_new/cache"
END = pd.Timestamp("2026-12-11"); CUT = pd.Timestamp("2025-01-01")

def tick(p): return np.select([p < 200, p < 500, p < 2000, p < 5000], [1., 2., 5., 10.], 25.)

def panel():
    c = ["date", "code", "prev", "open", "high", "low", "close", "volume", "value", "listed", "bid_vol", "offer_vol"]
    x = pd.concat([pd.read_parquet(f, columns=c) for f in sorted(glob.glob(str(RAW / "ss_2*.parquet")))] + [pd.read_parquet(ROOT / "data/cache/brief/idx_official.parquet", columns=c)])
    x["date"] = pd.to_datetime(x.date).astype("datetime64[ns]"); x = x[x.date <= END].drop_duplicates(["date", "code"], keep="last")
    m = {k: x.pivot(index="date", columns="code", values=k).astype(float) for k in c[2:]}
    C = m["close"].where(m["close"] > 0); m["C"] = C; last = C.ffill().shift(1)
    f = (m["prev"].where(m["prev"] > 0) / last).where(lambda q: (q - 1).abs() > 1e-4, 1.).fillna(1.)   # exchange reference price against the last close
    m["fac"] = f; m["adj"] = f[::-1].cumprod()[::-1].shift(-1).fillna(1.)
    d = pd.read_parquet(ROOT / "scripts/research/round14/w1_idx_bear/cache/divs.parquet", columns=["day", "sym", "dividend", "close_raw"])
    d = d[(d.dividend > 0) & (d.day <= END) & (d.day >= C.index[0])]; d["code"] = d.sym.str.replace("IDX:", "").str.replace(".JK", "")
    m["dy"] = (d.assign(y=(d.dividend / d.close_raw).clip(upper=.3) * .9).drop_duplicates(["day", "code"]).pivot(index="day", columns="code", values="y").reindex(index=C.index, columns=C.columns).fillna(0.))
    v = m["value"].fillna(0); act = (m["volume"] > 0).rolling(20, min_periods=20).mean(); m["v20"] = v.rolling(20, min_periods=20).mean()
    m["U"] = (m["volume"] > 0) & (act >= .9) & (C >= 60) & (m["v20"] >= 1e9)
    A = C * m["adj"]; tr = (1 + (A.ffill() / A.ffill().shift(1) - 1).fillna(0) + m["dy"]).cumprod().where(C.ffill().notna())
    m["TR"] = tr; m["high52"] = tr / tr.rolling(250, min_periods=200).max(); return m

def tables(skip=True):
    """code, month, statement date, 12-month profit (bn), equity (bn) from each monthly table."""
    o = []
    for f in sorted(glob.glob(str(RAW / "ratio_2*.parquet"))):
        ym = pd.Period(f[-14:-10] + "-" + f[-10:-8], "M")
        if ym < pd.Period("2021-01"): continue
        t = pd.read_parquet(f).drop_duplicates("code"); n = lambda c: pd.to_numeric(t[c], errors="coerce"); fd = pd.to_datetime(t.fsDate, errors="coerce")
        if skip and (fd.dropna().dt.is_quarter_end.mean() < .8 or (fd >= ym.end_time.normalize()).mean() > .03): continue
        o.append(pd.DataFrame(dict(code=t.code, m=ym, fs=fd, ttm=n("eps") * n("equity") / n("bookValue").where(n("bookValue") != 0), eq=n("equity"), cum=n("profitAttrOwner"), eps=n("eps"), bv=n("bookValue"), per=n("per"), sec=t.subSector)))
    return pd.concat(o).dropna(subset=["fs"])

def filed():
    """earliest upload time of each report on the exchange's site (round 12 file)."""
    q = {"tw1": "-03-31", "tw2": "-06-30", "tw3": "-09-30", "audit": "-12-31"}; f = json.load(open(ROOT / "data/results/research/idx_round12/filings.json"))
    r = [(k.split("|")[0], pd.Timestamp(k.split("|")[1] + q[k.split("|")[2]]), v) for k, v in f.items()]
    r = pd.DataFrame(r, columns=["code", "fs", "filed"]); r["filed"] = pd.to_datetime(r.filed, format="ISO8601"); return r

def days(idx, nth=10):
    """position of the nth session of each month (the last session if the month is shorter; an unfinished last month only if it got that far)"""
    p = pd.Series(1, idx).groupby(idx.to_period("M")); k = p.cumsum(); n = p.transform("size").clip(upper=nth); n[idx.to_period("M") == idx[-1].to_period("M")] = nth; return np.where(k == n)[0]

def clean(m, T):
    """Two checked profit columns: ttm_l = table EPS x listed shares at the month end (no book value); ttm_c = 12-month profit added up from the reported year-to-date figures."""
    L = (m["listed"].ffill()).groupby(m["C"].index.to_period("M")).last(); Lv = L.stack().rename("ls"); T = T.merge(Lv.rename_axis(["m", "code"]).reset_index(), on=["m", "code"], how="left")
    T["ttm_l"] = T.eps * T.ls / 1e9; T["shares_off"] = (T["eq"] * 1e9 / T.bv / T.ls - 1).abs() > .2
    u = T.dropna(subset=["cum"]).drop_duplicates(["code", "fs"]).set_index(["code", "fs"]).cum.to_dict(); g = lambda c, y, q: u.get((c, pd.Timestamp(y, 3 * q, 1) + pd.offsets.MonthEnd(0)), np.nan)
    v = {k: (x if k[1].month == 12 else x + g(k[0], k[1].year - 1, 4) - g(k[0], k[1].year - 1, k[1].month // 3)) for k, x in u.items() if k[1].is_quarter_end}
    T["ttm_c"] = [v.get(k, np.nan) for k in zip(T.code, T.fs)]; return T

def profits(m, T, nth=10, pit=None, lag=0, ep="ttm", su="ttm"):
    """Table M is used from the nth session of month M+1+lag. ep: this table's 12-month profit. su: its change between the last two statements, each as first seen.
    pit: a statement counts only once its upload time is before the decision day."""
    idx = m["C"].index; hist = {}; A, B = {}, {}; D = {idx[d].to_period("M"): d for d in days(idx, nth)}; P = pit.set_index(["code", "fs"]).filed.dt.normalize().to_dict() if pit is not None else None; best = {}
    for ym, t in T.groupby("m"):
        d = D.get(ym + 1 + lag)
        if d is None: continue
        a, b = {}, {}
        for c, fs, ve, vs in zip(t.code, t.fs, t[ep], t[su]):
            h = hist.setdefault(c, [])
            if P is not None and not P.get((c, fs), pd.Timestamp.max) < idx[d]:
                if c in best: a[c] = best[c]
            else:
                a[c] = best[c] = ve
                if np.isfinite(vs) and (not h or fs > h[-1][0]): h.append((fs, vs))
            if len(h) > 1 and (h[-1][0] - h[-2][0]).days < 100: b[c] = h[-1][1] - h[-2][1]
        A[d], B[d] = a, b
    f = lambda q: pd.DataFrame.from_dict({idx[k]: v for k, v in q.items()}, orient="index").reindex(columns=m["C"].columns)
    return f(A), f(B)

def score(m, ttm, dt, use=("sue", "ep", "hi"), U=None, dd=None):
    """rows = decision days; carries the last table forward one month when a month's table was skipped."""
    idx = m["C"].index; dd = days(idx) if dd is None else dd; D = idx[dd]; cap = (m["listed"] * m["C"]).loc[D] / 1e9; U = (m["U"] if U is None else U).loc[D]
    g = lambda q: q.reindex(ttm.index.union(D)).ffill(limit=2).loc[D]
    fac = dict(sue=g(dt) / cap, ep=g(ttm) / cap, hi=m["high52"].loc[D])
    r = [fac[k].replace([np.inf, -np.inf], np.nan).where(U).rank(axis=1, pct=True) for k in use]; s = sum(r) / len(r); s.index = dd; return s

def book(m, S, a, b, N=15, keep=30, k=1., cap=1e8, fill="close", limits="ref", dead=.5, part=None, rights=True, own=1., lots=True, skip=(), log=False, wcap=None):
    """Decide on S rows, trade next session at close or open. Costs k x (0.15% / 0.25% + one tick). part: cap an order at this share of the day's value."""
    idx = m["C"].index; J = m["C"].columns; C = m["_C"]; O = m["_O"]; FAC = m["_F"]; DY = m["_D"]; V = m["_V"]; H, L, PV = m["_H"], m["_L"], m["_P"]; VAL = m["_VAL"]; LC = m["_LC"]
    a = idx.searchsorted(pd.Timestamp(a)); b = idx.searchsorted(pd.Timestamp(b), "right"); cash = cap; pos = {}; eq = []; tr = []; sell = set(); buy = []; age = 0; W = []; fees = 0; traded = 0; lockn = [0, 0]
    dec = {d: r for d, r in zip(S.index, S.to_numpy()) if d >= a}
    for t in range(a, b):
        for j, p in list(pos.items()):
            if FAC[t, j] != 1.: p["sh"] = p["sh"] / FAC[t, j] if (rights or FAC[t, j] < .55 or FAC[t, j] > 1) else p["sh"]      # split, or rights sold at theory
            if DY[t, j] and np.isfinite(LC[t, j]): cash += p["sh"] * LC[t, j] * DY[t, j]
            if np.isfinite(C[t, j]) and V[t, j] > 0: p["last"], p["idle"] = C[t, j], 0
            else:
                p["idle"] += 1
                if FAC[t, j] != 1.: p["last"] *= FAC[t, j]
            if p["idle"] >= 60: cash += p["sh"] * p["last"] * dead; tr.append((p["t"], t, J[j], p["sh"] * p["last"] * dead / p["cost"] - 1, "dead", p["cost"])); del pos[j]; sell.discard(j)
        X = C if fill == "close" else O
        for j in list(sell):
            if j not in pos: sell.discard(j); continue
            x = X[t, j]
            if not (np.isfinite(x) and x > 0 and V[t, j] > 0): continue
            ch = C[t, j] / PV[t, j] - 1 if fill == "close" else x / PV[t, j] - 1; lim = m["_dn"][t, j] if limits == "ref" else -.066
            if limits and ((x <= L[t, j] and ch <= lim + .004) if fill == "close" else (ch <= lim + .004)): lockn[1] += 1; continue
            p = pos[j]; q = p["sh"]
            if part and q * x > part * VAL[t, j]: q = max(0, np.floor(part * VAL[t, j] / x / 100) * 100)
            if q <= 0: continue
            net = q * x * (1 - k * (.0025 + tick(x) / x)); cash += net; fees += q * x - net; traded += q * x; p["got"] += net; p["sh"] -= q
            if p["sh"] < 100: tr.append((p["t"], t, J[j], p["got"] / p["cost"] - 1, "exit", p["cost"])); del pos[j]; sell.discard(j)
        E = cash + sum(p["sh"] * p["last"] for p in pos.values()); age += 1
        for j in list(buy):
            if len(pos) >= N or age > 5: break
            x = X[t, j]
            if j in pos or not (np.isfinite(x) and x > 0 and V[t, j] > 0): continue
            ch = x / PV[t, j] - 1; lim = m["_up"][t, j] if limits == "ref" else .095
            if limits and ((x >= H[t, j] and ch >= lim - .004) if fill == "close" else (ch >= lim - .004)): lockn[0] += 1; continue
            amt = min(own * E / N, cash)
            if amt < .3 * own * E / N: break
            if part: amt = min(amt, part * VAL[t, j])
            px = x * (1 + k * (.0015 + tick(x) / x)); q = np.floor(amt / px / 100) * 100 if lots else amt / px
            if q <= 0: continue
            cash -= q * px; fees += q * (px - x); traded += q * x; pos[j] = dict(sh=q, cost=q * px, last=x, idle=0, t=t, got=0.); buy.remove(j)
        E = cash + sum(p["sh"] * p["last"] for p in pos.values()); eq.append(E)
        if log: W.append({J[j]: p["sh"] * p["last"] / E for j, p in pos.items()})
        if t in dec:
            s = dec[t]; o = np.where(np.isfinite(s))[0]; o = o[np.argsort(-s[o], kind="stable")]; o = [j for j in o if J[j] not in skip]
            if len(o) >= 45: top = set(o[:keep]); sell = {j for j in pos if j not in top}; buy = [j for j in o[:N] if j not in pos]; age = 0
    e = pd.Series(eq, idx[a:b]); T = pd.DataFrame(tr + [(p["t"], b - 1, J[j], (p["got"] + p["sh"] * p["last"]) / p["cost"] - 1, "open", p["cost"]) for j, p in pos.items()], columns="i o code ret why cost".split())
    e.attrs = dict(fees=fees, turn=traded / e.mean() / (len(e) / 245), lock=tuple(lockn)); return (e, T, W) if log else (e, T)

def prep(m):
    y = pd.read_parquet(ROOT / "data/cache/brief/idx_daily.parquet", columns=["open", "close"]).reset_index(); y["code"] = y.symbol.str.replace("IDX:", "").str.replace(".JK", ""); y["r"] = (y.open / y.close).where((y.open > 0) & (y.close > 0)); y["date"] = pd.to_datetime(y.date).dt.tz_localize(None).dt.normalize().astype("datetime64[ns]")
    y = y.drop_duplicates(["date", "code"]).pivot(index="date", columns="code", values="r").reindex(index=m["C"].index, columns=m["C"].columns); m["yopen"] = m["open"].where(m["open"] > 0).fillna(y * m["C"])      # exchange open is mostly blank before late 2024
    m["_C"] = m["C"].to_numpy(); m["_O"] = m["yopen"].to_numpy(); m["_F"] = m["fac"].to_numpy(); m["_D"] = m["dy"].to_numpy(); m["_V"] = m["volume"].fillna(0).to_numpy()
    m["_H"], m["_L"], m["_P"], m["_VAL"] = (m[k].to_numpy() for k in ("high", "low", "prev", "value")); m["_LC"] = m["C"].ffill().shift(1).to_numpy()
    P = m["_P"]; d = m["C"].index.to_numpy()[:, None]; up = np.select([P <= 200, P <= 5000], [.35, .25], .20)
    dn = np.where(d < np.datetime64("2023-06-05"), -.07, np.where(d < np.datetime64("2023-09-04"), -.15, np.where(d < np.datetime64("2025-04-08"), -up, -.15)))
    m["_up"], m["_dn"] = up, dn; return m

def st(e):
    r = e.pct_change().dropna(); y = len(r) / 245
    return dict(cagr=round(100 * ((e.iloc[-1] / e.iloc[0]) ** (1 / y) - 1), 1), sharpe=round(r.mean() / r.std() * 245 ** .5, 2), dd=round(100 * (e / e.cummax() - 1).min(), 1))
def years(e): r = e.pct_change().fillna(0); return (1 + r).groupby(r.index.year).prod().sub(1).mul(100).round(1).to_dict()
def save(name, o): json.dump(o, open(HERE / "out" / f"{name}.json", "w"), indent=0, default=str)
W1, W2 = ("2021-04-01", "2024-12-31"), ("2025-01-02", "2026-12-11")
