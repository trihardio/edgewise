"""All HKEX buyback reports -> data/hkbb.parquet; `hkbb.py prices` then fetches Yahoo daily prices for every code that ever bought back."""
import re, sys, pandas as pd
from pathlib import Path
from xls import rows
H = Path(__file__).resolve().parent; num = lambda v: float((re.findall(r"\d+(?:\.\d+)?", str(v).replace(",", "")) or ["nan"])[0])
if "prices" not in sys.argv:
    L = []; bad = 0
    for f in sorted((H / "data/hkbb").glob("*.xls")):
        try: q = rows(f)
        except Exception as e: bad += 1; print("bad", f.name, repr(e)[:60]); continue
        for r in q:
            c = str(r.get(1, "")).strip()
            if not re.fullmatch(r"\d{1,5}(\.0)?", c) or 4 not in r: continue
            d = r.get(3); d = pd.Timestamp("1899-12-30") + pd.Timedelta(days=d) if isinstance(d, float) else pd.to_datetime(str(d).strip()[:10], errors="coerce")
            L.append((pd.Timestamp(f.stem), str(r.get(0))[:40], int(float(c)), str(r.get(2))[:12], d, num(r[4]), str(r.get(7, ""))[:3], num(r.get(7, "")), num(r.get(10 if isinstance(r.get(10), float) else 13, "")), str(r.get(8, ""))[:20]))
    d = pd.DataFrame(L, columns=["file", "name", "code", "type", "traded", "shares", "cur", "paid", "pct_ytd", "how"]); d.to_parquet(H / "data/hkbb.parquet"); print(len(d), "bad files", bad, "codes", d.code.nunique()); print(d.groupby(d.file.dt.year).agg(n=("code", "size"), codes=("code", "nunique")).T.to_string()); print("report lag days", (d.file - d.traded).dt.days.quantile([.05, .5, .95]).tolist()); print(d.how.value_counts().head(5).to_dict())
else:
    sys.path.insert(0, str(H.parents[1] / "round20/us_arb")); import yh; yh.H = H / "data/yh"; yh.H.mkdir(exist_ok=True)
    codes = sorted(pd.read_parquet(H / "data/hkbb.parquet").code.unique()); codes = [c for c in codes if c < 10000]; n = 0
    for s in ["^HSI", "2800.HK", "ES3.SI", "^STI", "EWS", "STW.AX", "SGD=X", "HKD=X"] + [f"{c:04d}.HK" for c in codes]: n += yh.day(s, p1=1167609600 if s.endswith(".HK") else 631152000, pause=.15) is not None
    print("prices", n, "of", len(codes) + 8)
