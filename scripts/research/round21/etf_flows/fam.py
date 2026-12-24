"""Families of leveraged funds on one underlying: net directional money flow, lean, and the underlying's own daily return (from fund NAV)."""
import pandas as pd, numpy as np
from pathlib import Path
D = Path(__file__).parent / "data"
F = {  # underlying: {ticker: leverage}; the first fund gives the underlying's return
 "SPX": dict(SSO=2, SH=-1, SDS=-2, UPRO=3, SPXU=-3), "NDX": dict(QLD=2, PSQ=-1, QID=-2, TQQQ=3, SQQQ=-3), "DJI": dict(DDM=2, DOG=-1, DXD=-2, UDOW=3, SDOW=-3),
 "RUT": dict(UWM=2, RWM=-1, TWM=-2, URTY=3, SRTY=-3), "MID": dict(MVV=2, MYY=-1, MZZ=-2, UMDD=3, SMDD=-3), "SML": dict(SAA=2, SBB=-1, SDD=-2),
 "TEC": dict(ROM=2, REW=-2), "SEM": dict(USD=2, SSG=-2), "FIN": dict(UYG=2, SKF=-2, SEF=-1), "ENE": dict(DIG=2, DUG=-2), "MAT": dict(UYM=2, SMN=-2), "IND": dict(UXI=2, SIJ=-2),
 "DIS": dict(UCC=2, SCC=-2), "STA": dict(UGE=2, SZK=-2), "HLT": dict(RXL=2, RXD=-2), "UTL": dict(UPW=2, SDP=-2), "REA": dict(URE=2, SRS=-2, REK=-1), "BIO": dict(BIB=2, BIS=-2),
 "EFA": dict(EFO=2, EFZ=-1, EFU=-2), "EEM": dict(EET=2, EUM=-1, EEV=-2), "JPN": dict(EZJ=2, EWV=-2), "CHN": dict(XPP=2, FXP=-2, YXI=-1), "BRA": dict(UBR=2, BZQ=-2), "EUR_": dict(UPV=2, EPV=-2),
 "T20": dict(UBT=2, TBT=-2, TBF=-1, TTT=-3), "T10": dict(UST=2, PST=-2, TBX=-1), "HYG": dict(UJB=2, SJB=-1), "EUR": dict(ULE=2, EUO=-2), "JPY": dict(YCL=2, YCS=-2),
 "OIL": dict(UCO=2, SCO=-2), "GAS": dict(BOIL=2, KOLD=-2), "GLD": dict(UGL=2, GLL=-2), "SLV": dict(AGQ=2, ZSL=-2), "VIX": dict(VIXY=1, UVXY=2, SVXY=-1), "BTC": dict(BITO=1, BITI=-1, BITU=2, SBIT=-2), "ETH": dict(EETH=1, SETH=-1, ETHT=2, ETHD=-2)}
GROUP = {**{k: "index" for k in ("SPX","NDX","DJI","RUT","MID","SML")}, **{k: "sector" for k in ("TEC","SEM","FIN","ENE","MAT","IND","DIS","STA","HLT","UTL","REA","BIO")}, **{k: "country" for k in ("EFA","EEM","JPN","CHN","BRA","EUR_")},
 "T20":"bond","T10":"bond","HYG":"bond","EUR":"fx","JPY":"fx","OIL":"cmd","GAS":"cmd","GLD":"cmd","SLV":"cmd","VIX":"vix","BTC":"coin","ETH":"coin"}
def lev(s, idx):  # UVXY 2 -> 1.5 and SVXY -1 -> -0.5 on 2018-02-28; BITO family unchanged
    if s in ("UVXY", "SVXY"): return pd.Series(np.where(idx < pd.Timestamp("2018-02-28"), 2., 1.5) if s == "UVXY" else np.where(idx < pd.Timestamp("2018-02-28"), -1., -.5), idx)
def wide():
    d = pd.read_parquet(D / "nav.parquet"); d = d[d.d.dt.day_of_week < 5]; d = d[d.nav > 0]
    n = d.pivot(index="d", columns="s", values="nav"); a = d.pivot(index="d", columns="s", values="aum")
    return n, a
def panel():
    n, a = wide(); r = n.pct_change(fill_method=None); fl = a - a.shift(1) * (1 + r)  # dollars of new money at tonight's NAV
    out = {k: {} for k in ("ret", "net", "gross", "flow", "gflow", "ssi", "reb")}
    for u, m in F.items():
        L = pd.DataFrame({s: (lev(s, n.index) if s in ("UVXY", "SVXY") else pd.Series(float(l), n.index)) for s, l in m.items()}); A = a[list(m)]; f = fl[list(m)].where(A.shift(1).notna())
        f0 = next(iter(m)); q = pd.concat([r[s] / L[s] for s in m], axis=1); q.columns = list(m)
        out["ret"][u] = q[f0].fillna(q.median(axis=1)); out["net"][u] = (A * L).sum(axis=1, min_count=1); out["gross"][u] = (A * L.abs()).sum(axis=1, min_count=1)
        out["flow"][u] = (f * L).sum(axis=1, min_count=1); out["gflow"][u] = (f.abs() * L.abs()).sum(axis=1, min_count=1); out["reb"][u] = (A.shift(1) * (L ** 2 - L)).sum(axis=1, min_count=1)
        g = f / A.shift(1); out["ssi"][u] = (g * np.sign(L)).clip(-.5, .5).sum(axis=1, min_count=1)
    return {k: pd.DataFrame(v) for k, v in out.items()}
if __name__ == "__main__":
    p = panel()
    for u in F: assert abs(p["ret"][u]).max() < 1.0, (u, abs(p["ret"][u]).max())
    print("first day", {u: str(p["ret"][u].first_valid_index())[:7] for u in F}); print("2026 median gross $m", (p["gross"].loc["2026"].median() / 1e6).round(0).to_dict())
    print("biggest one-day moves", {u: round(float(p["ret"][u].abs().max()), 2) for u in F}); pd.to_pickle(p, D / "panel.pkl")
