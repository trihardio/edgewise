"""Put the fetched OKX pages into one parquet and drop the small files."""
import pandas as pd, eng as E
C = E.D / "okx_h"; f = E.D / "okx_h.parquet"; old = pd.read_parquet(f) if f.exists() else pd.DataFrame(columns=["name", "text"])
d = pd.concat([old, pd.DataFrame([(x.name, x.read_text()) for x in sorted(C.glob("*.json"))], columns=["name", "text"])]).drop_duplicates("name", keep="last"); d.to_parquet(f)
assert len(pd.read_parquet(f)) >= len(list(C.glob("*.json")))
for x in C.glob("*.json"): x.unlink()
print(len(d), "pages packed")
