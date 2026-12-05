"""Step 2g: company-name -> ticker map from IDX's per-day stock list (www.idx.id GetStockSummary, plain GET, UA 'Edgewise'), 3 dates so that names
delisted by 2026 are still there. Used only to find the TARGET ticker when a tender statement is filed under the bidder's code (e.g. TOWR for IBST)."""
from __future__ import annotations
import re, time
from pathlib import Path
import pandas as pd, requests

OUT = Path(__file__).resolve().parents[4] / "data/results/research/round9/merger-arb"

def norm(s: str) -> str:
    s = re.sub(r"(?i)\b(pt|p\.t\.|tbk|persero|\(persero\))\b\.?", " ", s)
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()

def main() -> None:
    rows = {}
    for d in ("20200615", "20230801", "20261204"):
        time.sleep(1.1)
        r = requests.get(f"https://www.idx.id/primary/TradingSummary/GetStockSummary?length=9999&start=0&date={d}", headers={"User-Agent": "Edgewise"}, timeout=90)
        for x in (r.json().get("data") or []):
            rows[x["StockCode"].strip()] = x["StockName"].strip()
    pd.DataFrame({"code": list(rows), "name": list(rows.values()), "norm": [norm(v) for v in rows.values()]}).to_csv(OUT / "idx_stock_names.csv", index=False)
    print(len(rows), "names")

if __name__ == "__main__":
    main()
