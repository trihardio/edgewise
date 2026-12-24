import numpy as np, pandas as pd, cal, warnings; warnings.filterwarnings("ignore")
C, O = cal.load(); r = cal.rets(C); I = C.index; T = []
ERA = [("all", "1927", "2026"), ("<13", "1927", "2012"), ("13-19", "2013", "2019"), ("20-26", "2020", "2026")]
def run(fam, name, assets, m):
    for s in assets:
        if s not in r: continue
        x = r[s].dropna(); mm = m.reindex(x.index).fillna(False).astype(bool); d = dict(fam=fam, w=name, s=s)
        for e, a, b in ERA:
            k = cal.stat(x[a:b], mm[a:b]) if len(x[a:b]) > 300 else {}
            d |= {f"{e}_{q}": k.get(q) for q in ("n", "raw", "ex", "t", "win")}
        T.append(d)
CTRY = "EWZ EWJ EWG EWU EWC EWA EWW EWH EWT EWY EWS EWM THD EIDO EPHE INDA TUR EZA EPOL EWI EWP EWQ EWN EWL EWD EWK EWO EIS ARGT ECH EPU GREK MCHI FXI VNM KSA QAT UAE NORW EDEN EFNL ENZL EEM EFA KWEB SPY QQQ IWM".split()
BOND = "VUSTX VFITX VFINX VWESX VWEHX TLT IEF SHY TIP LQD HYG ZN=F ZB=F TMF TYD".split()
EQ = "^GSPC ^RUT ^IXIC SPY QQQ IWM DIA".split()
f = lambda a, b, months=None, fr="Q": cal.start(I, fr, a, b) & (True if months is None else pd.Series(I.month.isin(months), I))
eq = pd.Series(1/3, r.index); r["CTRY"] = r[[c for c in CTRY if c in r and c not in ("SPY", "QQQ", "IWM", "EEM", "EFA")]].mean(axis=1); r["CTRYxSPY"] = r.CTRY - r.SPY; r["EEMxSPY"] = r.EEM - r.SPY
CT = CTRY + ["CTRY", "CTRYxSPY", "EEMxSPY"]
for h in (5, 10, 15): run("quarter", f"q 1-{h}", CT, f(1, h))
for n, mo in (("jan", [1]), ("apr", [4]), ("jul", [7]), ("oct", [10])): run("quarter", f"{n} 1-15", CT, f(1, 15, mo))
run("quarter", "other months 1-15", CT, cal.start(I, "M", 1, 15) & pd.Series(~I.month.isin([1, 4, 7, 10]), I)); run("quarter", "q end 5", CT, cal.end(I, "Q", 5, 1))
for a, b in ((5, 1), (4, 1), (3, 1), (7, 1), (10, 1), (1, 1)): run("bond", f"end {a}..{b}", BOND, cal.end(I, "M", a, b))
for a, b in ((1, 5), (1, 3), (1, 7)): run("bond", f"start {a}..{b}", BOND, cal.start(I, "M", a, b))
ox = cal.opex(I); q = ox[ox.month.isin([3, 6, 9, 12])]
for n, e in (("opex", ox), ("quad", q), ("nonquad", ox[~ox.isin(q)])):
    for a, b in ((-4, 0), (1, 5), (1, 1), (-9, -5), (0, 0), (1, 3)): run("opex", f"{n} {a}..{b}", EQ + ["VXX", "VIXY", "SVXY", "EEM", "TLT", "GLD"], cal.around(I, e, a, b))
me = I[cal.end(I, "M", 1, 1)]; ms = me[me.month.isin([2, 5, 8, 11])]
for a, b in ((-4, 0), (0, 0), (1, 5), (1, 1), (-9, 0)): run("msci", f"msci {a}..{b}", CT, cal.around(I, ms, a, b))
run("tax", "UStax apr 10-18", EQ + BOND, pd.Series((I.month == 4) & (I.day >= 10) & (I.day <= 18), I)); run("tax", "UStax after apr 19-30", EQ + BOND, pd.Series((I.month == 4) & (I.day > 18), I))
run("tax", "oz jun 15-30", ["EWA", "ENZL"], pd.Series((I.month == 6) & (I.day >= 15), I)); run("tax", "oz jul 1-15", ["EWA"], f(1, 10, [7])); run("tax", "uk apr 6-20", ["EWU"], pd.Series((I.month == 4) & (I.day >= 6) & (I.day <= 20), I)); run("tax", "india apr 1-15", ["INDA"], f(1, 10, [4])); run("tax", "japan last week mar", ["EWJ"], cal.end(I, "Q", 5, 1) & pd.Series(I.month == 3, I))
T = pd.DataFrame(T); T.to_parquet(cal.D / "scan1.parquet"); print(len(T), "cells")
def show(q, by="all_t", n=14):
    x = T.query(q).copy(); x = x.reindex(x[by].abs().sort_values(ascending=False).index).head(n)
    print("\n#", q); print(x[["w", "s", "all_n", "all_ex", "all_t", "<13_ex", "<13_t", "13-19_ex", "13-19_t", "20-26_ex", "20-26_t", "20-26_win"]].round(1).to_string(index=False, header=True))
show("s in ['CTRY','CTRYxSPY','EEMxSPY','EEM','EIDO','EWZ'] and fam=='quarter'", n=24); show("fam=='bond'", n=16); show("fam=='opex'", n=16); show("s in ['CTRY','CTRYxSPY','EEMxSPY','EEM'] and fam=='msci'", n=10); show("fam=='tax'", n=8)
