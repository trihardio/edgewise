"""Sina's main-contract series (symbol 0) back to 2005 for goods that also trade in the West. One small request at a time. finance.sina.com.cn's robots.txt is empty, stock2 has none (checked 2026-12-25)."""
import json, time, urllib.request, pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data/cn0"
for p in "CU AL ZN PB NI SN AU AG SC FU SR CF M Y A C P OI RM LH RR RB HC I SS RU WH B".split():
    f = D / f"{p}.parquet"
    if f.exists(): continue
    u = f"https://stock2.finance.sina.com.cn/futures/api/json.php/InnerFuturesNewService.getDailyKLine?symbol={p}0"
    try: d = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "paper-research-reader"}), timeout=60).read() or b"null") or []
    except Exception as e: print(p, "failed", repr(e)[:80], flush=True); time.sleep(5); continue
    if not d: print(p, "empty", flush=True); continue
    x = pd.DataFrame(d); x["d"] = pd.to_datetime(x.d); x = x.set_index("d").apply(pd.to_numeric, errors="coerce").astype("float64")
    t = f.with_suffix(".tmp"); x.to_parquet(t); t.rename(f); y = x.index.year
    print(p, len(x), str(x.index[0])[:10], str(x.index[-1])[:10], "flat bars", int((x.h == x.l).sum()), "zero open", int((x.o == 0).sum()), "zero close", int((x.c == 0).sum()), "days/yr min", int(pd.Series(y).value_counts().sort_index().iloc[1:-1].min()), flush=True); time.sleep(1.5)
