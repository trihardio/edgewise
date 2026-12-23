"""Drought monitor by state, IEM crop conditions, ENSO, BIS policy rates, CPI and real exchange rates."""
import sys, io, zipfile, net, pandas as pd
FIPS = dict(IA="19", IL="17", NE="31", MN="27", IN="18", SD="46", OH="39", KS="20", MO="29", ND="38", OK="40", TX="48", CO="08", MT="30", WA="53", WI="55")
def usdm():
    o = []
    for s, f in FIPS.items():
        for a, b in ((2000, 2008), (2009, 2017), (2018, 2026)):
            u = f"https://usdmdataservices.unl.edu/api/StateStatistics/GetDroughtSeverityStatisticsByAreaPercent?aoi={f}&startdate=1/1/{a}&enddate=12/31/{b}&statisticsType=1"
            d = pd.read_csv(io.BytesIO(net.get(u, f"usdm/{s}_{a}.csv", timeout=120))); d["st"] = s; o.append(d)
        print(s, len(o[-1]), flush=True)
    d = pd.concat(o); print(d.columns.tolist(), d.MapDate.min(), d.MapDate.max(), len(d)); d.to_parquet(net.D / "usdm.parquet")
def bis():
    for k, n in (("CBPOL", "pol"), ("LONG_CPI", "cpi"), ("EER", "eer")):
        z = zipfile.ZipFile(io.BytesIO(net.get(f"https://data.bis.org/static/bulk/WS_{k}_csv_flat.zip", f"bis_{n}.zip", timeout=300))); f = z.namelist()[0]
        h = pd.read_csv(z.open(f), nrows=3); print(k, [c for c in h.columns][:30]); print(h.iloc[0].to_dict() if k != "EER" else "")
if __name__ == "__main__":
    for a in sys.argv[1:]: globals()[a]()
