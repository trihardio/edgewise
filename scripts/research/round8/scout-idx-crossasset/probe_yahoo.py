"""Round 8 scout: probe Yahoo (yfinance) daily series. Data-quality only: first/last date, bars, flat/zero bars by year,
stale tail, longest calendar gap. NO returns or relationships are computed here (no holdout reads)."""
import sys, warnings, time, json
from pathlib import Path
import pandas as pd, yfinance as yf
warnings.filterwarnings("ignore")
OUT = Path(__file__).resolve().parents[4] / "data/results/research/round8/scout-idx-crossasset"
CACHE = OUT / "cache"; CACHE.mkdir(parents=True, exist_ok=True)

GROUPS = {
 "coal": ["MTF=F","NCF=F","NEWC=F","LQ=F","WHC.AX","NHC.AX","YAL.AX","BTU","CEIX","KOL"],
 "nickel": ["NI=F","JJN","NICK.L","DBB","LNKL.L","NIC=F"],
 "tin": ["TIN=F","JJT","TINM.L","SN=F"],
 "cpo": ["FCPO=F","KPO=F","PO=F","CPO=F","ZL=F","PALM.L","FCPO.KL"],
 "gold_silver_copper": ["GC=F","GLD","XAUUSD=X","GDX","SI=F","HG=F","COPX","CPER"],
 "oil": ["BZ=F","CL=F","USO","BNO","NG=F"],
 "fx_rates": ["IDR=X","USDIDR=X","DX-Y.NYB","UUP","^TNX","^FVX","^IRX","^TYX","IDRUSD=X"],
 "overnight": ["^GSPC","^IXIC","^NDX","SPY","QQQ","EIDO","^VIX","^JKSE","^N225","^HSI","^KS11","^STI","000001.SS","^AXJO","^NSEI","^KLSE","^TWII"],
 "asia_etf": ["EWS","EWM","THD","VNM","EPHE","EWT","EWY","EWH","FXI","MCHI","EWA","INDA"],
 "idx_sector_idx": ["^JKLQ45","^JKFIN","^JKMNG","^JKBIND","^JKAGRI","^JKINFA","^JKTRAD","^JKMISC","^JKPROP","^JKCONS","^JKIND","^JKIDX"],
 "stocks": ["ADRO.JK","ITMG.JK","PTBA.JK","BUMI.JK","INDY.JK","HRUM.JK","ADMR.JK","INCO.JK","ANTM.JK","NCKL.JK","MBMA.JK","TINS.JK",
            "AALI.JK","LSIP.JK","SIMP.JK","TAPG.JK","DSNG.JK","MDKA.JK","BRMS.JK","ARCI.JK","PSAB.JK","MEDC.JK","ENRG.JK","ELSA.JK","AKRA.JK",
            "INKP.JK","TKIM.JK","AMMN.JK","BBCA.JK","BBRI.JK","BMRI.JK","BBNI.JK","UNVR.JK","ASII.JK","TLKM.JK"],
}
def probe(t):
    f = CACHE / (t.replace("^","_").replace("=","_").replace("/","_") + ".csv")
    if f.exists():
        d = pd.read_csv(f, index_col=0, parse_dates=True)
    else:
        try:
            d = yf.download(t, start="1995-01-01", progress=False, auto_adjust=False, multi_level_index=False)
        except Exception as e:
            return {"t": t, "n": 0, "err": str(e)[:60]}
        if d is None or len(d) == 0: return {"t": t, "n": 0}
        d.to_csv(f)
    d = d.dropna(subset=["Close"])
    if len(d) == 0: return {"t": t, "n": 0}
    flat = ((d["Open"]==d["High"])&(d["High"]==d["Low"])&(d["Low"]==d["Close"]))
    zero = (d["Close"]<=0)|(d["Open"]<=0)
    zvol = (d.get("Volume", pd.Series(0, index=d.index))==0)
    y = d.index.year
    byyr = pd.DataFrame({"flat": flat.groupby(y).mean(), "zvol": zvol.groupby(y).mean(), "n": flat.groupby(y).size()})
    gaps = d.index.to_series().diff().dt.days
    return {"t": t, "n": len(d), "first": str(d.index.min().date()), "last": str(d.index.max().date()),
            "flat_all": round(float(flat.mean()),3), "zero_px": int(zero.sum()), "zvol_all": round(float(zvol.mean()),3),
            "maxgap_d": int(gaps.max()) if len(gaps)>1 else 0,
            "flat_by_year": {int(k): round(float(v),2) for k,v in byyr["flat"].items() if v>0.05},
            "n_by_year": {int(k): int(v) for k,v in byyr["n"].items() if k>=2009}}
if __name__ == "__main__":
    only = sys.argv[1:] or list(GROUPS)
    res = []
    for g in only:
        for t in GROUPS[g]:
            r = probe(t); r["group"] = g; res.append(r); time.sleep(0.3)
    (OUT / "probe_yahoo.json").write_text(json.dumps(res, indent=1))
    for r in res:
        if r["n"]: print(f'{r["group"][:8]:8} {r["t"]:10} n={r["n"]:5} {r["first"]}..{r["last"]} flat={r["flat_all"]} zvol={r["zvol_all"]} gap={r["maxgap_d"]}d')
        else: print(f'{r["group"][:8]:8} {r["t"]:10} NONE')
