"""KSEI month-end files, the parts no earlier round read: company debt (bonds, sukuk, notes), warrants, rights, and the share count of every stock. -> data/ksei_debt.parquet, ksei_warr.parquet, ksei_sh.parquet"""
import pathlib, zipfile, io, pandas as pd
ME = pathlib.Path(__file__).resolve().parent; K = ME.parents[1] / "round20/idx_ownership/data/ksei"; debt, warr, sh, seen = [], [], [], {}
for f in sorted(K.glob("*.zip")):
    try: z = zipfile.ZipFile(f); n = z.namelist()[0]; x = pd.read_csv(io.BytesIO(z.read(n)), sep="|", dtype=str, encoding="latin1", on_bad_lines="skip")
    except Exception as e: print("bad", f.name, e); continue
    x.columns = [c.strip() for c in x.columns]; t = x["Type"].str.strip().str.upper(); x["asof"] = pd.to_datetime(f.stem[-8:]); x["Code"] = x["Code"].str.strip(); num = pd.to_numeric(x["Sec. Num"], errors="coerce"); tot = [c for c in x.columns if c.startswith("Total")]
    x["num"] = num; x["price"] = pd.to_numeric(x["Price"], errors="coerce"); x["loc"] = pd.to_numeric(x[tot[0]], errors="coerce"); x["fgn"] = pd.to_numeric(x[tot[1]], errors="coerce"); x["retail"] = pd.to_numeric(x["Local ID"], errors="coerce"); x["type"] = t; k = ["asof", "Code", "type", "num", "price", "loc", "fgn", "retail"]
    seen[f.stem[-8:]] = t.value_counts().to_dict(); debt.append(x[t.str.contains("BOND|SUKUK|NOTE|MTN", na=False) & ~t.str.contains("GOVERN|CROWD", na=False)][k]); warr.append(x[t.isin(["WARRANT", "RIGHT"])][k]); sh.append(x[t.eq("EQUITY")][k])
for n, v in (("debt", debt), ("warr", warr), ("sh", sh)): v = pd.concat(v, ignore_index=True); v.to_parquet(ME / f"data/ksei_{n}.parquet"); g = v.groupby("asof").Code.nunique(); print(n, len(v), "files", len(g), g.iloc[[0, 12, 40, 80, 120, -1]].to_dict())
d = pd.concat(debt); print(d.groupby("type").Code.nunique().to_dict()); print(d.Code.drop_duplicates().sample(25, random_state=3).tolist()); a = sorted(seen); print("gaps over 40 days:", [(x, y) for x, y in zip(a, a[1:]) if (pd.Timestamp(y) - pd.Timestamp(x)).days > 40])
