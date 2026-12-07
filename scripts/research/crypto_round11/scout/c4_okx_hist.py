"""Scout 2c (cont.): OKX market-data-history earliest date with 8-day windows."""
import io, json, zipfile
from datetime import datetime, timezone, timedelta
import probe_lib as P
ms = lambda s: int(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp() * 1000)
iso = lambda t: datetime.fromtimestamp(int(t) / 1000, timezone.utc).strftime("%Y-%m-%d")
O = "https://www.okx.com/api/v5/public/market-data-history"
for mod, name in ((3, "fundingrates"), (2, "candles")):
    for b in ("2022-01-01", "2023-01-01", "2024-01-01", "2025-01-01", "2025-07-01", "2025-10-01"):
        e = (datetime.fromisoformat(b) + timedelta(days=8)).strftime("%Y-%m-%d")
        r = P.get(O, params={"module": mod, "instType": "SWAP", "instIdList": "BTC-USDT-SWAP", "dateAggrType": "daily", "begin": ms(b), "end": ms(e)}, gap=1.1)
        j = r.json() if r is not None and r.status_code == 200 else {}
        files = [(g["dateTs"], g["filename"], g["sizeMB"], g["url"]) for dd in j.get("data", []) for det in dd.get("details", []) for g in det.get("groupDetails", [])]
        print(name, b, "status", None if r is None else r.status_code, "files", len(files), (iso(files[0][0]), iso(files[-1][0]), files[0][2]) if files else None, j.get("msg", "")[:100], flush=True)
        if files and name == "fundingrates" and b == "2025-10-01":
            r2 = P.get(files[0][3], gap=0.5)
            with zipfile.ZipFile(io.BytesIO(r2.content)) as z:
                txt = z.read(z.namelist()[0]).decode("utf-8", "ignore").splitlines()
            print("  sample", files[0][1], len(r2.content), "B,", len(txt) - 1, "rows;", txt[0], "|", txt[1], "|", sum("BTC-USDT-SWAP" in t for t in txt), "BTC-USDT-SWAP rows")
            (P.PROBE / files[0][1]).write_bytes(r2.content)
