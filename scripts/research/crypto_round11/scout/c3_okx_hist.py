"""Scout 2c (cont.): depth of OKX market-data-history (module 1 trades, 2 candles, 3 funding rates), daily aggregation; one funding sample file."""
import io, json, zipfile
from datetime import datetime, timezone
import probe_lib as P
ms = lambda s: int(datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp() * 1000)
iso = lambda t: datetime.fromtimestamp(int(t) / 1000, timezone.utc).strftime("%Y-%m-%d")
O = "https://www.okx.com/api/v5/public/market-data-history"
res = {}
for mod, name in ((1, "trades"), (2, "candles"), (3, "fundingrates")):
    for b, e in (("2018-01-01", "2018-01-31"), ("2020-01-01", "2020-01-31"), ("2021-01-01", "2021-01-31"), ("2022-01-01", "2022-01-31"), ("2023-01-01", "2023-01-31"), ("2024-01-01", "2024-01-31")):
        r = P.get(O, params={"module": mod, "instType": "SWAP", "instIdList": "BTC-USDT-SWAP", "dateAggrType": "daily", "begin": ms(b), "end": ms(e)}, gap=1.1)
        j = r.json() if r is not None and r.status_code == 200 else {}
        files = [(g["dateTs"], g["filename"], g["sizeMB"], g["url"]) for dd in j.get("data", []) for det in dd.get("details", []) for g in det.get("groupDetails", [])]
        res[f"{name} {b}"] = {"n_files": len(files), "first": iso(files[0][0]) if files else None, "last": iso(files[-1][0]) if files else None, "sizeMB_first": files[0][2] if files else None, "msg": j.get("msg")}
        print(name, b, res[f"{name} {b}"], flush=True)
        if files and name == "fundingrates" and b == "2024-01-01":
            r2 = P.get(files[0][3], gap=0.5)
            if r2 is not None and r2.status_code == 200:
                with zipfile.ZipFile(io.BytesIO(r2.content)) as z:
                    nm = z.namelist()[0]; txt = z.read(nm).decode("utf-8", "ignore").splitlines()
                print("  sample", files[0][1], len(r2.content), "B,", len(txt) - 1, "rows;", txt[0], "|", txt[1], "|", sum(1 for t in txt if "BTC-USDT-SWAP" in t), "BTC rows")
                (P.PROBE / files[0][1]).write_bytes(r2.content)
(P.OUT / "c3_okx_hist.json").write_text(json.dumps(res, indent=1))
