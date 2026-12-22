"""US panel: float32 arrays (adjusted O/H/L/C, raw close, dollar volume), point-in-time S&P 500/400/600 and Nasdaq-100 membership. load(start) builds data/us.npz once."""
import json, sys, warnings; warnings.filterwarnings("ignore"); sys.dont_write_bytecode = True
from pathlib import Path
import numpy as np, pandas as pd
HERE = Path(__file__).resolve().parent; D = HERE / "data"; NDX = HERE.parents[1] / "ndx_history"
ETF = ["SPY", "QQQ", "MDY", "IJR", "IWM", "RSP", "^VIX", "^IRX", "TLT", "GLD", "BIL"]
REN = dict(x.split(">") for x in """FB>META ANTM>ELV WLP>ELV BLL>BALL HRS>LHX CTL>LUMN KORS>CPRI COH>TPR PCLN>BKNG SYMC>GEN NLOK>GEN UTX>RTX BBT>TFC HCN>WELL HCP>DOC PEAK>DOC JEC>J WLTW>WTW
RE>EG GPS>GAP FBHS>FBIN ABC>COR TMK>GL CBG>CBRE DPS>KDP ADS>BFH PKI>RVTY FLT>CPAY CDAY>DAY MYL>VTRS COG>CTRA HFC>DINO ESV>VAL LUK>JEF FII>FHI CBS>PSKY VIAC>PSKY PARA>PSKY DWDP>DD ARNC>HWM KFT>MDLZ PCS>TMUS
Q>IQV LB>BBWI LTD>BBWI DISCA>WBD SQ>XYZ BRKB>BRK-B BFB>BF-B MMC>MRSH WPI>AGN ACE>CB GCI>TGNA CCE>CCEP TYC>JCI SWY>ACI MHP>SPGI MHFI>SPGI PX>LIN BHGE>BKR BHI>BKR HAR>HAR IR>TT WIN>WIN NYX>ICE NU>ES JOY>JOY SAI>LDOS FTR>FYBR
VIAB>PSKY LTM>LTM CTRP>TCOM PNX>PNX UA>UAA NSM>NSM ZMH>ZBH WPX>WPX SMI>SMI FRX>FRX QRTEA>QRTEA LVNTA>LVNTA HP>HP LSI>LSI TRIP>TRIP DLPH>APTV""".split())
def ndx_members(day):
    ch = sorted(json.loads((NDX / "changes.json").read_text()), key=lambda c: c["effective"], reverse=True); tk = [t for t in json.loads((NDX / "ticker_changes.json").read_text()) if t["old"] != t["new"]]
    st = {l.split(",")[0] for l in (NDX / "today.csv").read_text().splitlines() if l and not l.startswith("#")} - {"symbol"}; seg = []; hi = pd.Timestamp("2100-01-01")
    for c in ch: d = pd.Timestamp(c["effective"]); seg.append((d, hi, set(st))); st = (st - {a["ticker"] for a in c["added"]}) | {r["ticker"] for r in c["removed"]}; hi = d
    ren = {t["old"]: t["new"] for t in tk}
    return [(a, b, {ren.get(x, x) for x in s} | s) for a, b, s in seg]
def load():
    f = D / "us.npz"
    if not f.exists():
        fs = sorted((D / "px").glob("*.parquet")); spy = next(q for q in (pd.read_parquet(x, columns=["sym", "day"], filters=[("sym", "==", "SPY")]) for x in fs) if len(q)).day
        days = pd.DatetimeIndex(sorted(d for d in spy if pd.Timestamp("2004-01-01") <= d < pd.Timestamp("2026-12-22"))); syms = sorted(set().union(*[set(pd.read_parquet(x, columns=["sym"]).sym) for x in fs])); col = {s: n for n, s in enumerate(syms)}
        a = {k: np.full((len(days), len(syms)), np.nan, "float32") for k in ("O", "H", "L", "C", "raw", "DV")}
        for x in fs:
            p = pd.read_parquet(x).drop_duplicates(["sym", "day"]); p = p[p.c > 0]; i = days.get_indexer(p.day); p, i = p[i >= 0], i[i >= 0]; j = p.sym.map(col).to_numpy(); fac = (p.ac / p.c).to_numpy()
            for k, y in dict(O=p.o * fac, H=p.h * fac, L=p.l * fac, C=p.ac, raw=p.c, DV=p.c * p.v).items(): a[k][i, j] = y
        bad = (a["O"] <= 0) | ~np.isfinite(a["O"]); a["O"][bad] = np.nan
        snaps = json.loads((D / "snaps.json").read_text()); miss = []
        for u, sn in snaps.items():
            m = np.zeros(a["C"].shape, bool); ks = sorted(k for k in sn if not (u == "sp600" and k < "2021-04-01") and not (u == "sp400" and k < "2011-04-01"))
            for k, nx in zip(ks, ks[1:] + ["2026-12-31"]):
                lo, hi = days.searchsorted(pd.Timestamp(k)), days.searchsorted(pd.Timestamp(nx)); js = [col[q] for q in (s if s in col else REN.get(s, s) for s in sn[k]) if q in col]
                m[lo:hi, js] = True; m[lo:hi] &= np.isfinite(a["C"][lo:hi]); miss.append((u, k, len(sn[k]), len(sn[k]) - m[lo:min(hi, lo + 5)].any(0).sum() if hi > lo else 0))
            a[u] = m
        m = np.zeros(a["C"].shape, bool)
        for lo, hi, s in ndx_members(days):
            x, y = days.searchsorted(max(lo, pd.Timestamp("2016-12-19"))), days.searchsorted(hi); js = [col[q] for q in s if q in col]; m[x:y, js] = True; miss.append(("ndx", str(lo.date()), len(s), len(s) - len(js)))
        a["ndx"] = m & np.isfinite(a["C"])
        mm = pd.DataFrame(miss, columns=["u", "k", "n", "miss"]); mm["y"] = mm.k.str[:4]; (mm.groupby(["u", "y"])[["miss", "n"]].sum().pipe(lambda x: x.miss / x.n * 100).unstack(0).round(1)).to_csv(D / "missing.csv")
        np.savez(f, day=days.values, sym=np.array(syms), **a)
    z = np.load(f); return {k: z[k] for k in z.files}
def roll(x, n, f, mp=None): return getattr(pd.DataFrame(x).rolling(n, min_periods=mp or int(.9 * n)), f)().to_numpy("float32")
def lag(x, n=1): y = np.full_like(x, np.nan); y[n:] = x[:-n]; return y
