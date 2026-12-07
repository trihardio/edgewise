"""Scout 2a: first/last metrics day on the archive vs the symbol's first cached perp bar, for 24 sample symbols (one listing each)."""
import json, re
import pandas as pd
import probe_lib as P
B = P.ROOT / "data/cache/binance_vision/perp_1h"
syms = ["BTCUSDT","ETHUSDT","BNBUSDT","XRPUSDT","DOGEUSDT","SOLUSDT","LINKUSDT","ADAUSDT","AXSUSDT","GALAUSDT","ENSUSDT","PEOPLEUSDT","IMXUSDT","APTUSDT","ARBUSDT","1000PEPEUSDT","WIFUSDT","ENAUSDT","ONDOUSDT","LUNAUSDT","FTTUSDT","BNXUSDT","MATICUSDT","SUIUSDT"]
res = {}
for s in syms:
    f = B / f"{s}.parquet"
    p0 = pd.read_parquet(f, columns=[]).index.min() if f.exists() else None
    pl = pd.read_parquet(f, columns=[]).index.max() if f.exists() else None
    k, _, st = P.s3_list(f"data/futures/um/daily/metrics/{s}/", max_pages=8)  # each day = .zip + .zip.CHECKSUM key
    days = sorted(m.group(1) for x in k if (m := re.search(r"(\d{4}-\d{2}-\d{2})\.zip$", x[0])))
    res[s] = {"perp_first_bar": str(p0)[:10], "perp_last_bar": str(pl)[:10], "n_files": len(days), "first": days[0] if days else None,
              "last": days[-1] if days else None, "mb": round(sum(x[1] for x in k if x[0].endswith(".zip")) / 1e6, 1), "status": st}
    print(s, res[s], flush=True)
(P.OUT / "a5_metrics_sample.json").write_text(json.dumps(res, indent=1))
