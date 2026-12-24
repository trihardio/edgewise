"""Changes missing from Wikipedia's tables for June to December 2026, read from S&P's own dated releases on press.spglobal.com (24 Dec 2026). Adds them to data/sp_events.parquet."""
import pandas as pd
from pathlib import Path
D = Path(__file__).resolve().parent / "data"; v = pd.read_parquet(D / "sp_events.parquet")
T_ = """2026-06-01 2026-05-27 500 FDXF -
2026-06-02 2026-05-27 500 - EPAM
2026-06-22 2026-06-05 500 MRVL,FLEX POOL,CPB
2026-06-29 2026-06-23 500 HONA CAG
2026-08-05 2026-07-31 500 FERG EA
2026-09-21 2026-09-04 500 BE,P,ILMN TAP,TTD,BLDR
2026-09-21 2026-09-04 600 HRI,DK,AXTI,ARQT,ATRC,CPRI,SAM,TAP,TTD,BLDR NABL,SHEN,MATW,VRRM,FBRT,NXRT,AMSF,CCOI,CORT,EAT
2026-10-06 2026-10-01 500 TWLO WBD,CTVA
2026-11-04 2026-10-30 500 OKTA KVUE
2026-12-01 2026-11-23 600 TGLS HZO
2026-12-02 2026-11-23 600 GRDN PAYC
2026-12-02 2026-11-23 500 SN AES
2026-12-21 2026-12-04 500 LNG,ROIV ARE,MOS
2026-12-21 2026-12-04 400 LTH,TGTX ROIV,WHR
2026-12-21 2026-12-04 600 ARE,MOS,WHR,COLD,GTX,MGNI,CDNA,FIGR QDEL,LTH,TGTX,KOP,NAVI,FMC,ADAM,AGNT
2026-12-16 2026-12-11 600 PRM OGN"""
have = set(zip(v.eff.dt.strftime("%Y-%m-%d"), v.ix, v.side, v.t)); rows = []
for l in T_.split("\n"):
    e, a, i, p, m = l.split()
    for s, w in (("add", p), ("rem", m)):
        rows += [(pd.Timestamp(e), pd.Timestamp(a), i, s, t, t, "S&P release", False, (pd.Timestamp(e) - pd.Timestamp(a)).days) for t in w.split(",") if t != "-" and (e, i, s, t) not in have]
v = pd.concat([v, pd.DataFrame(rows, columns=v.columns)], ignore_index=True); v.to_parquet(D / "sp_events.parquet"); print("added", len(rows), "now", len(v))
