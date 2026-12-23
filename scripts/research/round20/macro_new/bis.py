"""BIS bulk files to small parquets: daily policy rates, monthly CPI (year on year), real broad exchange rate, daily dollar rates."""
import zipfile, io, net, pandas as pd
def read(n, k, keep, flt):
    z = zipfile.ZipFile(io.BytesIO(net.get(f"https://data.bis.org/static/bulk/WS_{k}_csv_flat.zip", f"bis_{n}.zip", timeout=300))); o = []
    for h in pd.read_csv(z.open(z.namelist()[0]), usecols=lambda c: c.split(":")[0] in keep, chunksize=300000, dtype=str):
        h.columns = [c.split(":")[0] for c in h.columns]; o.append(h[flt(h)])
    d = pd.concat(o); d["c"] = d.REF_AREA.str[:2]; d["v"] = pd.to_numeric(d.OBS_VALUE, errors="coerce"); return d
def piv(d): x = d.pivot_table(index="TIME_PERIOD", columns="c", values="v", aggfunc="last"); x.index = pd.to_datetime(x.index); return x
p = piv(read("pol", "CBPOL", {"FREQ", "REF_AREA", "TIME_PERIOD", "OBS_VALUE"}, lambda h: h.FREQ.str[0] == "D")); p.to_parquet(net.D / "bis_pol.parquet"); print("pol", p.shape, p.index[-1], p.iloc[-5:].ffill().iloc[-1].round(2).to_dict())
c = piv(read("cpi", "LONG_CPI", {"FREQ", "REF_AREA", "TIME_PERIOD", "OBS_VALUE", "UNIT_MEASURE"}, lambda h: (h.FREQ.str[0] == "M") & h.UNIT_MEASURE.str.startswith("771"))); c.to_parquet(net.D / "bis_cpi.parquet"); print("cpi", c.shape, c.index[-1], c.ffill().iloc[-1].round(1).to_dict())
e = piv(read("eer", "EER", {"FREQ", "EER_TYPE", "EER_BASKET", "REF_AREA", "TIME_PERIOD", "OBS_VALUE"}, lambda h: (h.FREQ.str[0] == "M") & h.EER_TYPE.str.startswith("R") & h.EER_BASKET.str.startswith("B"))); e.to_parquet(net.D / "bis_reer.parquet"); print("reer", e.shape, e.index[-1])
x = piv(read("xru", "XRU", {"FREQ", "REF_AREA", "TIME_PERIOD", "OBS_VALUE", "COLLECTION"}, lambda h: h.FREQ.str[0] == "D")); x.to_parquet(net.D / "bis_xru.parquet"); print("xru", x.shape, x.index[-1], {k: str(x[k].first_valid_index())[:7] for k in ("ID", "BR", "IN", "KR", "MX", "ZA", "TR", "CL", "CO", "PL", "TH", "PH", "MY", "TW", "SG", "HU", "CZ") if k in x})
