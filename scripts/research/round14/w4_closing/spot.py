"""Hand check of three A_X25_D1 design trades against the raw minute rows (no pipeline code on the path)."""
import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import core
t = pd.read_parquet(core.WORK / "trades.parquet")
t = t[(t.cell == "A_X25_D1") & (t.date <= core.DESIGN_END) & t.gate]
for why in ("target", "stop", "time"):
    r = t[t.why == why].iloc[3]
    m = core.kb.minutes(r.code).tz_convert("Asia/Jakarta")
    day = m.loc[str(r.date.date())]
    lastc = day.between_time("00:00", "14:49").close.iloc[-1]
    pr = day.between_time("15:00", "15:00").close.iloc[0]
    nxt = m.loc[str((m.index.normalize().tz_localize(None).unique()[list(m.index.normalize().tz_localize(None).unique()).index(r.date) + 1]).date())]
    s1 = nxt.between_time("00:00", "11:29")
    print(f"{r.code} {r.date.date()} L={lastc} P={pr} md={100*(lastc-pr)/lastc:.2f}% | fill {r.fill} stop {r.stop} tgt {r.target} -> {r.why} exit {r.exit:.1f} R={r.R:+.2f}")
    print("   next morning: open", s1.open.iloc[0], "min low", s1.low.min(), "max high", s1.high.max(), "s1 close", s1.close.iloc[-1], "| first min high>=tgt+tick at",
          (s1.index[(s1.high >= r.target + core.tick(r.target))][:1].strftime("%H:%M").tolist()), "first low<=stop at", (s1.index[(s1.low <= r.stop)][:1].strftime("%H:%M").tolist()))
