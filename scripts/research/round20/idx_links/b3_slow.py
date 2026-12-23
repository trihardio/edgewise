"""Slow link: does a commodity complex's own trend (futures and foreign producers) say what the Indonesian names do over the next month, beyond their own trend?"""
from ln import *
p = load("2005-01-01", ("O", "Cf", "U", "v20", "sec", "X", "br")); idx, pos, U = p["idx"], p["pos"], p["U"]; T = len(idx)
def drv(t):
    d = pd.read_parquet(D / "world" / (t.replace("=", "_") + ".parquet")).set_index("date").adj; d.index = d.index.astype("datetime64[ns]"); d = d[d > 0]; return d.reindex(d.index.union(idx)).ffill(limit=7).reindex(idx)
K = dict(coal=("MTF=F WHC.AX NHC.AX YAL.AX 1088.HK 1898.HK 1171.HK BTU", "ADRO AADI ADMR PTBA ITMG HRUM INDY BUMI BYAN GEMS DOID DEWA KKGI MYOH TOBA BSSR MBAP MCOL ARII PTRO UNTR DSSA BRAU BORN KIJA SMMT ABMM CUAN"),
  nickel=("NICK.L NIC.AX VALE IGO.AX", "INCO ANTM MBMA NCKL HRUM NICL DKFT ZINC IFSH NICE"), cpo=("CPO=F ZL=F 2445.KL 1961.KL 2291.KL E5H.SI EB5.SI", "AALI LSIP SIMP SSMS TAPG DSNG SGRO BWPT TBLA SMAR UNSP STAA TLDN PALM CSRA GZCO JAWA"),
  gold=("GC=F SI=F GDX NEM 2899.HK", "ANTM MDKA PSAB BRMS ARCI HRTA EMAS SQMI"), oil=("BZ=F CL=F STO.AX WDS.AX XLE 0883.HK", "MEDC ENRG ELSA RAJA PGAS AKRA ESSA RUIS WINS LEAD SHIP APEX"),
  metal=("HG=F ALI=F COPX BHP.AX RIO.AX GLEN.L", "TINS MDKA AMMN CITA KRAS ISSP ANTM INCO"))
W = {}
for k, (ds, _) in K.items():
    q = {}
    for t in ds.split():
        try: q[t] = np.log(drv(t)).diff().clip(-.2, .2)
        except FileNotFoundError: pass
    q = pd.DataFrame(q); v = q.rolling(250, min_periods=120).std().shift(1); W[k] = (q / v).mean(axis=1, skipna=True).fillna(0)       # equal-risk basket of the complex
W = pd.DataFrame(W); W.to_parquet(D / "complex.parquet"); lev = W.cumsum(); js = {k: [pos[c] for c in v[1].split() if c in pos] for k, v in K.items()}
lg = np.log(p["Cf"]); F = {h: exc(p, np.clip(fwd(p, h), -.8, 1.5)) for h in (20, 60)}; own = {}
def bas(A, k): m = U[:, js[k]]; return np.where(m.sum(1) >= 2, np.nanmean(np.where(m, A[:, js[k]], np.nan), 1), np.nan)
mv = lambda n: np.vstack([np.full((n, lg.shape[1]), np.nan), lg[n:] - lg[:-n]]); n = 0
for w in (20, 60, 120, 250):
    s = (lev - lev.shift(w)) / w ** .5; s = s / s.rolling(750, min_periods=250).std(); O_ = mv(w); mk = np.nanmedian(np.where(U, O_, np.nan), 1)
    for h in (20, 60):
        y = pd.DataFrame({k: bas(F[h], k) for k in K}, idx); o = pd.DataFrame({k: bas(O_, k) - mk for k in K}, idx); o = o / o.rolling(750, min_periods=250).std(); A = pd.concat([y.stack(future_stack=True), s.stack(future_stack=True), o.stack(future_stack=True)], axis=1, keys=list("yso")).dropna(); d = A.index.get_level_values(0); A = A[np.isin(idx.get_indexer(d) % h, [0])]; n += 1
        X_ = np.column_stack([np.ones(len(A)), A.s, A.o]); b = np.linalg.lstsq(X_, A.y, rcond=None)[0]; e = A.y - X_ @ b; g = pd.DataFrame(X_ * e.to_numpy()[:, None]).groupby(A.index.get_level_values(0).to_numpy()).sum().to_numpy(); iv = np.linalg.inv(X_.T @ X_); se = np.sqrt(np.diag(iv @ (g.T @ g) @ iv)); yr = A.index.get_level_values(0).year
        up = A[A.s > .5]; dn = A[A.s < -.5]; both = A[(A.s > .5) & (A.o > 0)]; lag = A[(A.s > .5) & (A.o <= 0)]
        print(f"w{w} h{h} link b {100 * b[1]:+.2f} t {b[1] / se[1]:+.1f} own b {100 * b[2]:+.2f} t {b[2] / se[2]:+.1f} | up {100 * up.y.mean():+.1f}% ({len(up)}) down {100 * dn.y.mean():+.1f}% | up and leading {100 * both.y.mean():+.1f}% up but lagging {100 * lag.y.mean():+.1f}% ({len(lag)}) | up by 5y", " ".join(f"{a}-{a + 4}:{100 * up.y[(up.index.get_level_values(0).year >= a) & (up.index.get_level_values(0).year < a + 5)].mean():+.1f}" for a in (2007, 2012, 2017, 2022)), "| by complex", {k: round(100 * float(up.y[up.index.get_level_values(1) == k].mean()), 1) for k in K}, flush=True)
log("b3_slow", n, "commodity complex trend and next month of the linked names")
