"""ASIC gross short positions, one file a week (Wednesday, else Tuesday/Thursday), June 2010 on -> data/asic.parquet. Published four business days later."""
import time, io, requests
from pathlib import Path
import pandas as pd
H = Path(__file__).resolve().parent; D = H / "data/asic"; D.mkdir(parents=True, exist_ok=True)
S = requests.Session(); S.headers["User-Agent"] = "paper-research-reader"
bad = 0
for w in pd.date_range("2010-06-16", "2026-12-16", freq="7D"):
    f = D / f"{w:%Y%m%d}.csv"
    if f.exists(): continue
    for o in (0, -1, 1, -2):
        u = f"https://download.asic.gov.au/short-selling/RR{w + pd.Timedelta(days=o):%Y%m%d}-001-SSDailyAggShortPos.csv"
        try: r = S.get(u, timeout=40)
        except requests.RequestException: time.sleep(5); continue
        time.sleep(.15)
        if r.status_code == 200 and len(r.content) > 5000 and b"<html" not in r.content[:300].lower():
            t = f.with_suffix(".part"); t.write_bytes(r.content); t.rename(f); break
    else: bad += 1; print("none", w.date(), r.status_code, flush=True)
L = []
for f in sorted(D.glob("*.csv")):
    b = f.read_bytes(); t = b.decode("utf-16" if b[:2] in (b"\xff\xfe", b"\xfe\xff") else "latin-1")
    d = pd.read_csv(io.StringIO(t), sep="\t" if "\t" in t[:200] else ",", skipinitialspace=True)
    d.columns = [c.strip().strip('"') for c in d.columns]; d = d.iloc[:, :5]; d.columns = ["name", "code", "short", "issue", "pct"]
    d["code"] = d.code.astype(str).str.strip(); d["name"] = d.name.astype(str).str.strip(); d["date"] = pd.Timestamp(f.stem)
    for c in ("short", "issue", "pct"): d[c] = pd.to_numeric(d[c], errors="coerce")
    L.append(d)
d = pd.concat(L); d.to_parquet(H / "data/asic.parquet", index=False); print(len(d), d.groupby(d.date.dt.year).code.nunique().to_dict(), "bad", bad)
