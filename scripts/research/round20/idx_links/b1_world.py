"""Map: does a basket of IDX stocks still move after its commodity or foreign relative moved? Driver dated t (known before Jakarta opens t+1), fill open t+1."""
from ln import *
p = load("2005-01-01", ("O", "Cf", "U", "v20", "sec", "X")); idx, pos, U = p["idx"], p["pos"], p["U"]
def drv(t):
    d = pd.read_parquet(D / "world" / (t.replace("=", "_").replace("^", "_") + ".parquet")).set_index("date").adj.dropna(); d.index = d.index.astype("datetime64[ns]"); d = d[d > 0]
    return d.reindex(d.index.union(idx)).ffill(limit=7).reindex(idx)
L = dict(coal=("MTF=F WHC.AX NHC.AX YAL.AX 1088.HK 1898.HK BTU".split(), "ADRO AADI ADMR PTBA ITMG HRUM INDY BUMI BYAN GEMS DOID DEWA KKGI MYOH TOBA BSSR MBAP MCOL ARII PTRO UNTR DSSA BRAU BORN KIJA SMMT ABMM".split()),
  nickel=("NICK.L NIC.AX VALE IGO.AX".split(), "INCO ANTM MBMA NCKL HRUM NICL DKFT CITA ZINC IFSH NICE".split()),
  cpo=("CPO=F ZL=F 2445.KL 1961.KL 2291.KL E5H.SI F34.SI EB5.SI".split(), "AALI LSIP SIMP SSMS TAPG DSNG SGRO BWPT TBLA SMAR UNSP STAA TLDN PALM CSRA GZCO JAWA".split()),
  gold=("GC=F SI=F GDX NEM 2899.HK".split(), "ANTM MDKA PSAB BRMS ARCI HRTA EMAS SQMI AMMN".split()),
  oil=("BZ=F CL=F STO.AX WDS.AX XLE 0883.HK".split(), "MEDC ENRG ELSA RAJA PGAS AKRA ESSA RUIS WINS LEAD SHIP APEX PTRO".split()),
  metal=("HG=F ALI=F COPX BHP.AX RIO.AX GLEN.L 2600.HK".split(), "ANTM INCO TINS MDKA AMMN CITA KRAS ISSP".split()),
  astra=("C07.SI".split(), "ASII UNTR AALI AUTO ASGR".split()), salim=("0142.HK 5JS.SI".split(), "INDF ICBP SIMP LSIP".split()), telkom=(["TLK"], ["TLKM"]),
  banks=("EIDO THD EEM EWZ O39.SI U96.SI D05.SI 1023.KL".split(), "BBCA BBRI BMRI BBNI BBTN BDMN BNGA NISP".split()), big=("EIDO EEM SPY QQQ ^HSI ^STI FXI".split(), "BBCA BBRI BMRI TLKM ASII UNVR BBNI GGRM ICBP KLBF SMGR INDF UNTR CPIN".split()),
  tech=("QQQ SOXX BTC-USD".split(), "GOTO BUKA EMTK BELI DCII MTDL MLPT WIFI".split()))
n = 0; F = {h: fwd(p, h) for h in (1, 5, 20)}; X = {h: exc(p, F[h]) for h in F}
for g, (ds, fs) in L.items():
    js = [pos[c] for c in fs if c in pos]; m = U[:, js]
    y = {h: np.nanmean(np.where(m, np.clip(X[h][:, js], -.8, 1), np.nan), 1) for h in F}
    for d in ds:
        try: s = drv(d)
        except FileNotFoundError: continue
        out = []
        for k in (1, 5, 20):
            q = np.log(s / s.shift(k)); z = (q / q.rolling(250, min_periods=120).std()).to_numpy()
            for h in F:
                ok = np.isfinite(z) & np.isfinite(y[h]); step = np.zeros(len(z), bool); step[::h] = True; o = ok & step; n += 1
                if o.sum() < 60: out.append("   na   "); continue
                yr = idx.year[o]; c = np.corrcoef(z[o], y[h][o])[0, 1]; hi = 100 * y[h][o & (z > 1)].mean() - 100 * y[h][o].mean(); half = [np.corrcoef(z[o][yr <= 2016], y[h][o][yr <= 2016])[0, 1] if (yr <= 2016).sum() > 50 else np.nan, np.corrcoef(z[o][yr > 2016], y[h][o][yr > 2016])[0, 1]]
                out.append(f"{c * o.sum() ** .5:+.1f}/{hi:+.2f}({half[0] * (yr <= 2016).sum() ** .5:+.1f},{half[1] * (yr > 2016).sum() ** .5:+.1f})")
        print(f"{g[:6]:<6} {d:<8} " + " ".join(out), flush=True)
log("b1_world", n, "driver to basket map: t-stat, mean excess after a >1 sd up move")
