"""Share classes of one company, twin listings and bullion trusts: long the cheap one, short the dear one (Yahoo daily, round 19 us_factory; 2005 to Dec 2026)."""
import duckdb, numpy as np, pandas as pd, pathlib
from cef import st, yrs
H = pathlib.Path(__file__).parent; D = H / "data"; U = H.parents[1] / "round19/us_factory/data"
PR = """AKO-A AKO-B|BF-A BF-B|BIO BIO-B|BRK-A BRK-B|CRD-A CRD-B|CWEN CWEN-A|GEF GEF-B|GTN GTN-A|HEI HEI-A|HVT HVT-A|LEN LEN-B|MOG-A MOG-B|PBR PBR-A|TAP TAP-A|UHAL UHAL-B|WSO WSO-B|BH BH-A|GOOG GOOGL|FOX FOXA|NWS NWSA|UA UAA|LBRDA LBRDK
LBTYA LBTYK|RUSHA RUSHB|CENT CENTA|UONE UONEK|LILA LILAK|LLYVA LLYVK|FWONA FWONK|BATRA BATRK|Z ZG|SENEA SENEB|BELFA BELFB|KELYA KELYB|CCL CUK|EBR EBR-B|CIG CIG-C|BBD BBDO|WLY WLYB|MKC MKC-V|GLIBA GLIBK|AGM AGM-A|TECK TCKRF|RIO RTNTF|BHP BHPLF
PHYS GLD|PSLV SLV|SPPP PPLT|CEF GLD|IAU GLD|GTU GLD|SRUUF URA|BATRA BATRK|LSXMA LSXMK|DISCA DISCK|VIA VIAB|GLIBA LBRDA|NRG CWEN|OPRA OPRA|QRTEA QRTEB|EVLV EVLV|DGICA DGICB|MOG-A MOG-B|ATRO ATROB|PLYM PLYM|INVA INVA|BWL-A BWLA|SAZ-A SAZ|EL EL|NYT NYT""".replace("\n", "|").split("|")
PR = sorted({tuple(x.split()) for x in PR if len(set(x.split())) == 2})
if __name__ == "__main__":
    S = sorted({a for p in PR for a in p}); y = duckdb.sql(f"select sym,d,h,l,c,v from '{U}/yh.parquet' where sym in ({','.join(repr(k) for k in S)}) order by sym,d").df(); y["d"] = pd.to_datetime(y.d); y = y.drop_duplicates(["sym", "d"])
    dv = duckdb.sql(f"select symbol sym, report_date::date d, amount::double a from '{U}/defeatbeta/data/US/stock_dividend_events.parquet' where symbol in ({','.join(repr(k) for k in S)})").df(); dv["d"] = pd.to_datetime(dv.d)
    X = {k: y.pivot(index="d", columns="sym", values=k).astype("f8") for k in "hlcv"}; dd = dv.pivot_table(index="d", columns="sym", values="a", aggfunc="sum").reindex(X["c"].index).reindex(columns=X["c"].columns).fillna(0)
    pd.to_pickle(dict(X=X, dv=dd), D / "pairs.pkl"); have = [p for p in PR if p[0] in X["c"] and p[1] in X["c"]]; print("pairs with both", len(have), "missing", [p for p in PR if p not in have])
    for a, b in have:
        q = (np.log(X["c"][a]) - np.log(X["c"][b])).dropna(); d = q.diff(); dev = q - q.rolling(60, min_periods=30).mean(); f = q.shift(-6) - q.shift(-1)
        print(f"{a}/{b}: n{len(q)} dsd{100*d.std():.1f} ac{d.autocorr():.2f} c{dev.corr(f):.2f} dev{100*dev.std():.1f}", end="; ")
