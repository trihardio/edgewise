import io, subprocess, pandas as pd, zipfile
from pathlib import Path
D = Path(__file__).parent / "data"
def get(u):            # curl checks certificates against the system store, which knows the ECB's issuer
    return subprocess.run(["curl", "-sSfL", "-m", "90", u], capture_output=True, check=True).stdout
def fred(s):
    d = pd.read_csv(io.BytesIO(get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={s}")), na_values="."); d.columns = ["d", s]
    return d.set_index(pd.to_datetime(d.d))[s].astype(float)
S = ["DTB3","DGS1","DGS2","DGS3","DGS5","DGS10","DGS20","DGS30"] + [f"IR3TIB01{c}M156N" for c in ("EZ","JP","GB","AU","CA","CH","KR","MX","NZ","NO","SE","PL","ID")] + ["IRSTCI01IDM156N","IRSTCB01IDM156N","INTDSRIDM193N"]
o = {}
for s in S:
    try: o[s] = fred(s); print(s, o[s].index[0].date(), o[s].dropna().index[-1].date(), end="; ")
    except Exception as e: print(s, "ERR", str(e)[:40], end="; ")
pd.DataFrame(o).to_parquet(D / "x_rates.parquet")
z = zipfile.ZipFile(io.BytesIO(get("https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip"))); e = pd.read_csv(z.open(z.namelist()[0]), na_values="N/A", index_col=0, parse_dates=True)
e = e.loc[:, ~e.columns.str.startswith("Unnamed")].sort_index(); e.to_parquet(D / "x_ecb.parquet"); print("\necb", e.index[0].date(), e.index[-1].date(), e.shape)
y = {}
for t in ("2Y", "5Y", "10Y", "30Y"):
    d = pd.read_csv(io.BytesIO(get(f"https://data-api.ecb.europa.eu/service/data/YC/B.U2.EUR.4F.G_N_A.SV_C_YM.SR_{t}?format=csvdata&startPeriod=2015-01-01"))); y["DE" + t] = pd.Series(d.OBS_VALUE.to_numpy(float), pd.to_datetime(d.TIME_PERIOD))
print("ecb yc", y["DE10Y"].index[-1].date())
try:
    j = []
    for u in ("https://www.mof.go.jp/english/policy/jgbs/reference/interest_rate/historical/jgbcme_all.csv", "https://www.mof.go.jp/english/policy/jgbs/reference/interest_rate/jgbcme.csv"):
        d = pd.read_csv(io.BytesIO(get(u)), skiprows=1, encoding="cp932", na_values="-", index_col=0); d.index = pd.to_datetime(d.index, errors="coerce"); j.append(d[d.index.notna()]["10Y"].astype(float))
    y["JP10Y"] = pd.concat(j); y["JP10Y"] = y["JP10Y"][~y["JP10Y"].index.duplicated(keep="last")]; print("jgb", y["JP10Y"].index[-1].date())
except Exception as e: print("jgb ERR", e)
pd.DataFrame(y).to_parquet(D / "x_yc.parquet")
