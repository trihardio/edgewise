"""Snapback without net asset values: a fund (or preferred share) against the ten names that move most like it. Markets no earlier round used: London investment trusts, Sydney investment companies; and US preferreds
with the shield (dead ones in). usage: twin.py uk|au|pfd [cost multiple] [extra delay]. Every fit uses earlier data only."""
import sys, urllib.parse, itertools, warnings; warnings.filterwarnings("ignore")
from cef import *
Y = D / "yh"; W19 = R19 / "wildcard/data"
def bills(ix): return pd.read_parquet(Y / "BIL.parquet").adj.pct_change().reindex(ix).fillna(0)
def clean(c):
    """drop single prints that jump over 25% from both the last and the next good price; London quotes sometimes flip between pence and pounds"""
    m = c.rolling(9, center=True, min_periods=3).median(); return c.where((c / m - 1).abs() < .35)
def yahoo(sfx, L, tax):
    X = {}
    for s in dict.fromkeys(L):
        f = Y / (urllib.parse.quote(s + sfx, safe="") + ".parquet")
        if f.exists(): d = pd.read_parquet(f); X[s] = d[d.index >= "2004-01-01"] if len(d) > 500 else None
    X = {k: v for k, v in X.items() if v is not None}; F = {k: pd.DataFrame({s: v[k] for s, v in X.items()}).astype("f8") for k in ("close", "high", "low", "volume", "div")}
    n = F["close"].notna().sum(axis=1); F = {k: v[n > 20] for k, v in F.items()}; c = clean(F["close"].where(F["close"] > 0)); cf = c.ffill(limit=5)
    dv = F["div"].fillna(0); y = dv / cf.shift(); dv = dv.where(y < .25, dv / 100); dv = dv.where(dv / cf.shift() > .0004, dv * 100); y = (dv / cf.shift()).clip(0, .12).fillna(0)
    r = (cf.pct_change(fill_method=None).clip(-.5, .5) + y).fillna(0); vol = F["volume"]; usd = (c * vol / (100 if sfx == ".L" else 1)).rolling(60, min_periods=30).median()
    fresh = (vol > 0).rolling(20, min_periods=10).mean() > .9; u = c.notna() & (c.rolling(250, min_periods=200).count() >= 200) & (usd > (100_000 if sfx == ".L" else 40_000)) & fresh
    h, l, lc = np.log(F["high"].where(F["high"] > 0)), np.log(F["low"].where(F["low"] > 0)), np.log(c); eta = (h + l) / 2; s2 = (4 * (lc - eta) * (lc - eta.shift(-1))).clip(-.01, .01).shift(1).rolling(250, min_periods=60).mean()
    tick = (.5 if sfx == ".L" else .005) / c; cost = .0005 + np.maximum(np.sqrt(s2.clip(lower=0)), np.maximum(tick, .004)).clip(upper=.04) / 2 + tax / 2
    if __name__ == "__main__":
        fl = (c.diff() == 0).where(c.notna()); g = fl.groupby(fl.index.year).mean().mean(axis=1); print("names a year", u.groupby(u.index.year).max().sum(axis=1).to_dict()); print("flat share", {k: round(float(v), 2) for k, v in g.items()}, "jumps over 30%", int((r.abs() > .3).sum().sum()), "bad prints dropped", int((F["close"].notna() & c.isna()).sum().sum())); print("median one-way cost %.2f%%" % (100 * cost.where(u).stack().median()))
    return r, u, cost, c
BDC = """ARCC MAIN OBDC ORCC FSK GBDC HTGC TSLX BXSL PSEC NMFC BBDC TCRD CSWC TRIN MFIC AINV OCSL FSC FSFR CCAP CGBD TCG SLRC SUNS TCPC GAIN GLAD FDUS PNNT PFLT SAR SCM TPVG HRZN WHF MRCC OFS PTMN KCAP GSBD BCSF CION NCDL MSDL KBDC PSBD RWAY OXSQ TICC RAND EQS ICMB CPTA GARS ABDC HCAP MVC TINY TURN GECC ACAS AFC MCGC KED PCAP FCRD OHAI MCC
NLY AGNC STWD BXMT RITM NRZ TWO CIM MFA PMT NYMT ARR DX IVR ORC EARN EFC RC LADR ARI KREF TRTX GPMT BRSP CLNC ABR RWT WMC CHMI AOMR MITT SACH FBRT ACRE LOAN CMO HTS CYS ANH AI NCT RAS NRF GKK JRT NLY SLD JMP CXS MTGE BMNM NEWT SEVN REFI LFT AJX GAJX CHMI RPT""".split()
def us_list(L):
    """named US stocks from round 19's Yahoo file, dividends from defeatbeta; the dead ones that Yahoo dropped are missing"""
    import duckdb; U = R19 / "us_factory/data"; q = ",".join(repr(k) for k in dict.fromkeys(L)); y = duckdb.sql(f"select sym,d::date d,h high,l low,c as close,v volume from '{U}/yh.parquet' where sym in ({q}) and d>='2004-01-01' order by sym,d").df().drop_duplicates(["sym", "d"]); y["d"] = pd.to_datetime(y.d)
    F = {k: y.pivot(index="d", columns="sym", values=k).astype("f8") for k in ("close", "high", "low", "volume")}; dv = duckdb.sql(f"select symbol sym, report_date::date d, amount::double a from '{U}/defeatbeta/data/US/stock_dividend_events.parquet' where symbol in ({q})").df(); dv["d"] = pd.to_datetime(dv.d)
    c = F["close"]; dd = dv.pivot_table(index="d", columns="sym", values="a", aggfunc="sum").reindex(c.index).reindex(columns=c.columns).fillna(0); cf = c.ffill(limit=5); r = (cf.pct_change(fill_method=None).clip(-.5, .5) + (dd / cf.shift()).clip(0, .12).fillna(0)).fillna(0); u = c.notna() & (c.rolling(250, min_periods=200).count() >= 200) & ((c * F["volume"]).rolling(60, min_periods=30).median() > 3e5) & (c > 2)
    h, l, lc = np.log(F["high"]), np.log(F["low"]), np.log(c); e = (h + l) / 2; s2 = (4 * (lc - e) * (lc - e.shift(-1))).shift(1).rolling(250, min_periods=60).mean(); print("names", c.shape[1], "missing", [k for k in dict.fromkeys(L) if k not in c]); return r, u, .0005 + np.maximum(np.sqrt(s2.clip(lower=0)), .01 / c).clip(upper=.03) / 2, c
def cef():
    """positive control: the US closed-end funds without their net asset values"""
    p = np.load(D / "cef_panel.npz"); ix, sy = pd.DatetimeIndex(p["days"]), list(p["syms"]); f = lambda k: pd.DataFrame(p[k], ix, sy); return f("R").astype("f8"), f("elig").astype(bool), f("C").astype("f8"), f("px").astype("f8")
def pfd():
    P = pd.read_pickle(W19 / "pfd_panel.pkl"); g = P["close"].notna().sum(axis=1) > 5; c, a, v = (P[k][g].astype("f4") for k in ("close", "adj", "volume")); ix = c.index; Q = pd.read_pickle(W19 / "pfd_dead.pkl").reindex(ix).astype("f4")
    al = Q.bfill().notna() & Q.ffill().notna(); obs = Q.notna().rolling(250, min_periods=60).mean(); Qf = Q.ffill().where(al); fresh = Q.notna().rolling(3, min_periods=1).max() > 0
    u1 = ((c * v).rolling(60, min_periods=30).median() > 2e5) & (c.rolling(250, min_periods=120).count() >= 120) & (c > 3); u2 = (obs > .4) & fresh & (Qf > 3); r1 = a.pct_change(fill_method=None).clip(-.6, .6); r2 = Qf.pct_change(fill_method=None).clip(-.95, .6).fillna(0).where(al)
    for s, t in Q.apply(lambda s: s.last_valid_index()).items():
        j = ix.get_loc(t)
        if t < ix[-30] and j + 1 < len(ix): p = Q.at[t, s]; r2.iloc[j + 1, r2.columns.get_loc(s)] = -.5 if p < 15 else min(0., 25 / p - 1)
    H_ = (np.log(P["high"].loc[ix].clip(lower=.01)) + np.log(P["low"].loc[ix].clip(lower=.01))) / 2; lc = np.log(c); sp = np.sqrt((4 * (lc - H_) * (lc - H_.shift(-1))).shift(1).rolling(250, min_periods=120).mean().clip(lower=0)).clip(lower=.01 / np.exp(lc), upper=.03)
    del P, H_, lc; C_ = pd.concat([c, Qf], axis=1); r = pd.concat([r1, r2 + .06 / 252], axis=1).fillna(0).astype("f4"); u = pd.concat([u1, u2], axis=1).fillna(False).astype(bool); return r, u, (sp.reindex(columns=C_.columns).fillna(.005) / 2 + .0005).astype("f4"), C_
def peers(r, u, k=10):
    ix = r.index; mk = r.where(u.shift(1, fill_value=False)).mean(axis=1).fillna(0); pq = np.zeros(r.shape, "f4"); per = ix.to_period("Q"); rv = r.to_numpy("f4")
    for q in per.unique():
        b = np.where(per == q)[0]; a = b[0]
        if a < 260: continue
        c = np.flatnonzero(u.iloc[a - 60:a].any().to_numpy())
        if len(c) < 15: continue
        z = pd.DataFrame(rv[a - 250:a][:, c] - mk.to_numpy()[a - 250:a, None]).rolling(3).sum().corr().to_numpy(copy=True); np.fill_diagonal(z, -9); top = np.argsort(-np.nan_to_num(z, nan=-9), 1)[:, :k]; pq[np.ix_(b, c)] = rv[np.ix_(b, c)][:, top].mean(2)
    return mk, pd.DataFrame(pq, ix, r.columns)
def signal(r, u, pq):
    """forecast of the next 10 days against the average name: yearly slope on the gap to the peers, earlier years only"""
    cs = (r - pq).cumsum(); d = (cs.rolling(60).mean() - cs).where(u & (pq != 0)); d = d.sub(d.mean(axis=1), axis=0); f = r.rolling(10).sum().shift(-12); f = f.where(u).sub(f.where(u).mean(axis=1), axis=0); X, F_ = d.to_numpy("f4"), f.to_numpy("f4"); out = np.full(X.shape, np.nan, "f4"); sl = {}
    yr = r.index.year.to_numpy()
    for y in np.unique(yr):
        a = np.flatnonzero(yr == y)[0] - 13
        if a < 500: continue
        x, z = X[:a:3].ravel(), F_[:a:3].ravel(); m = np.isfinite(x) & np.isfinite(z)
        if m.sum() < 3000: continue
        x, z = np.clip(x[m], -.15, .15), np.clip(z[m], -.2, .2); b = float((x * z).sum() / (x * x).sum()); sl[int(y)] = round(b, 2); out[yr == y] = np.clip(X[yr == y], -.25, .25) * max(b, 0)
    return out, sl
def gates(m):
    e = (1 + m).cumprod(); v = m.rolling(20).std(); L = lambda z: z.astype(float).shift(1).fillna(0)
    return (L(e < e.rolling(200).mean()) + L(e < e.rolling(100).mean()) + L(e < e.rolling(50).mean()) + L(v > v.rolling(500, min_periods=250).quantile(.8))) / 4
def size(x, t, bl, fc):
    if not t: return x
    v = np.sqrt(np.maximum((x ** 2).rolling(40).mean(), (x ** 2).ewm(halflife=8).mean())).shift(1) * 252 ** .5; z = (t / v).clip(upper=1).fillna(1).to_numpy(); h = z[0]; o = np.empty(len(z))
    for i in range(len(z)):
        if abs(z[i] / h - 1) > .1: h = z[i]
        o[i] = h
    s = pd.Series(o, x.index); e = s.shift(1).fillna(1); return e * x - s.diff().abs().fillna(0) * fc + (1 - e) * bl
def beta(r, mk):
    a = mk.rolling(3).sum(); z = r.rolling(3).sum(); n = dict(window=250, min_periods=150); c = z.mul(a, axis=0).rolling(**n).mean() - z.rolling(**n).mean().mul(a.rolling(**n).mean(), axis=0); return (c.div(a.rolling(**n).var(), axis=0) * .7 + .3).clip(0, 2.5).shift(1).fillna(1)
if __name__ == "__main__":
    mkt = sys.argv[1]; mult = float(sys.argv[2]) if len(sys.argv) > 2 else 1.; dl = 1 + (int(sys.argv[3]) if len(sys.argv) > 3 else 0)
    if mkt == "pfd": r, u, C, px = pfd()
    elif mkt == "bdc": r, u, C, px = us_list(BDC)
    elif mkt == "cef": r, u, C, px = cef()
    else: import lic_dl as L_; r, u, C, px = yahoo(*((".L", L_.UK, .005) if mkt == "uk" else (".AX", L_.AU, 0.)))
    ix = r.index; bl = bills(ix); mk, pq = peers(r, u); sig, sl = signal(r, u, pq); print("slopes", sl); g = gates(mk).to_numpy()[:, None]; B = beta(r, mk).to_numpy("f4"); Cn = C.where(u).ffill().to_numpy("f8"); R_ = r.to_numpy("f8")
    s0 = int(np.argmax(np.isfinite(sig).sum(1) >= 15)); y0 = ix[s0].year; print("starts", ix[s0].date(), "names", r.shape[1]); ok = (px > 15).to_numpy() & (px / px.shift(60) > .85).to_numpy() if mkt == "pfd" else None; A = {}
    show("average name", mk[s0:], str(y0))
    for K, kap, q in itertools.product((10, 20), (0, .01, .02), (0, 1) if mkt == "pfd" else (0,)):
        s = sig - (B - 1) * g * kap; s = np.where(ok, s, np.nan) if q else s; x, w, cd = book(s, R_, Cn, K, 2, s0, delay=dl, mult=mult); x = pd.Series(x, ix)[s0:]
        for t in (0, .1, .15): A[(K, kap, q, t)] = size(x, t, bl[s0:], .004 * mult); 
        show(f"K{K} tilt{kap} q{q} cost/yr {100*252*cd[s0:].mean():.1f}%", x, str(y0)); show("      sized 10%", A[(K, kap, q, .1)], str(y0))
    A = pd.DataFrame(A); print(A.shape[1], "versions"); c = pd.concat([A[(A[A.index.year < y].mean() / A[A.index.year < y].std()).idxmax()][A.index.year == y] for y in range(y0 + 2, 2027)]); show("YEARLY CHOICE", c, str(y0 + 2)); print(yrs(c)); show("average of all", A.mean(axis=1), str(y0 + 2)); print("average name", yrs(mk[str(y0 + 2):])); c.rename("ret").rename_axis("date").to_csv(D / f"twin_{mkt}_{mult:g}_{dl}.csv")
    if mult == 1 and dl == 1:
        rg = np.random.default_rng(5); q = []
        for i in range(10): nz = np.repeat(rg.normal(0, np.nanstd(sig), (len(ix) // 63 + 1, r.shape[1])), 63, 0)[:len(ix)]; q.append(st(pd.Series(book(np.where(np.isfinite(sig), nz, np.nan), R_, Cn, 10, 2, s0)[0], ix)[str(y0 + 2):]))
        q = pd.DataFrame(q); print("random names: median", q.median().to_dict(), "best sr", q.sr.max())
