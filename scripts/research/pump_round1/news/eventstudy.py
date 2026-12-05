"""Raw reaction table (no stops, no costs): perp return from the first open after the release to +6h/+24h/+72h, by event type and split.
Events whose window would reach the cut are dropped (never reads a bar >= 2024-07-01)."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import evlib as L
import score as S

rows = []
for name, kinds in (("N1_perp", ["DELIST_PERP"]), ("N1_spot", ["DELIST_SPOT", "REMOVE_SPOT"]), ("N1_mon", ["MONITOR"]),
                    ("N2_bin", ["LIST_SPOT"]), ("N2_upbit", ["UPBIT_KRW"])):
    for split in ("train", "valid"):
        ev = S.event_set(name if name != "N1_mon" else "N1_mon", split) if name != "N1_mon" else S.event_set("N1_mon", split)
        for _, e in ev.iterrows():
            b = L.load_perp(e.perp, "1h")
            if b is None:
                continue
            L.assert_event_ok(e.t_known)
            pos = int(b.index.searchsorted(e.t_known, side="right"))
            if pos < 2 or pos + 73 > len(b) or b.index[min(pos + 72, len(b) - 1)] >= L.CUT:
                continue
            o = b["open"].iloc[pos]
            rows.append({"set": name, "split": split, "ticker": e.ticker, "r6": b["open"].iloc[pos + 6] / o - 1, "r24": b["open"].iloc[pos + 24] / o - 1, "r72": b["open"].iloc[pos + 72] / o - 1})
R = pd.DataFrame(rows)
R.to_csv(L.OUT / "event_study.csv", index=False)
g = R.groupby(["set", "split"]).agg(n=("ticker", "size"), **{f"mean_{h}_%": (h, lambda x: round(100 * x.mean(), 1)) for h in ("r6", "r24", "r72")},
                                    **{f"med_{h}_%": (h, lambda x: round(100 * x.median(), 1)) for h in ("r24", "r72")},
                                    down72=("r72", lambda x: round(100 * (x < 0).mean())))
print(g.to_string())
