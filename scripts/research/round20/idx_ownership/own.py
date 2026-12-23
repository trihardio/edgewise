"""KSEI zips -> one table: month end x stock x holder type (shares held in KSEI accounts, 9 local and 9 foreign types)."""
import io, zipfile
import numpy as np, pandas as pd, panel
T = [f"{a}_{b}" for a in ("L", "F") for b in ("IS", "CP", "PF", "IB", "ID", "MF", "SC", "FD", "OT")]
def build():
    R = []
    for f in sorted((panel.D / "ksei").glob("Bal*.zip")):
        z = zipfile.ZipFile(f); t = z.read(z.namelist()[0]).decode("latin1"); d = pd.read_csv(io.StringIO(t), sep="|", dtype=str); d.columns = [c.strip() for c in d.columns]
        c = list(d.columns); i = next(k for k, x in enumerate(c) if x.lower().startswith("local is")); d = d[d[c[2]].str.strip().str.upper() == "EQUITY"]; o = pd.DataFrame(dict(date=pd.to_datetime(d[c[0]].str.strip(), format="%d-%b-%Y"), code=d[c[1]].str.strip(), num=d[c[3]], price=d[c[4]]))
        for k, n in enumerate(T[:9]): o[n] = d[c[i + k]]
        for k, n in enumerate(T[9:]): o[n] = d[c[i + 10 + k]]
        for n in ["num", "price"] + T: o[n] = pd.to_numeric(o[n].astype(str).str.replace(",", ""), errors="coerce").astype(float)
        o["file"] = f.stem[-8:]; R.append(o)
    x = pd.concat(R); x.to_parquet(panel.D / "own.parquet"); return x
if __name__ == "__main__":
    x = build(); s = x[T].sum(axis=1); g = x.groupby("file"); print(pd.DataFrame(dict(date=g.date.first(), n=g.size(), scrip=(s / x.num).groupby(x.file).median(), zero=(s == 0).groupby(x.file).mean(), foreign=x[T[9:]].sum(axis=1).groupby(x.file).sum() / s.groupby(x.file).sum())).round(3).to_string())
