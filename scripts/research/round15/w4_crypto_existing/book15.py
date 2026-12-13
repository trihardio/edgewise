"""Swing limit plans / LDS / DNS book under policies (round 14.5 pools and book machinery, read-only)."""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "round14_5" / "b_crypto"))
import numpy as np, pandas as pd
import book, bc, pools

OUT = Path(__file__).resolve().parent / "out"
P = pd.read_pickle(bc.OUT / "pools.pkl")
B = book.bear_of("L3")
LOW = book.LOW
D = book.DAYS

def pol(L, S, lds, dns):
    return {"L": L, "S": S, "lds": lds, "dns": dns}

def const(v): return book.const(v)

POL = {
    "S0 (P1f: swing long off in fast-bear, short on)": pol((~B) * LOW, const(LOW), const(1.0), const(0.25)),
    "P0 (before D-190)": pol(const(LOW), const(LOW), const(1.0), const(0.25)),
    "S2 swing shorts off (design: no short state positive)": pol((~B) * LOW, const(0.0), const(1.0), const(0.25)),
    # in-sample descriptive only (cells not choosable on design): LDS half size outside shared bull, LDS half in fast-bear, DNS off in mixed
    "L1a LDS 0.5% unless shared bull [in-sample]": pol((~B) * LOW, const(LOW), pd.Series(np.where(book.SH == "bull", 1.0, 0.5), index=D), const(0.25)),
    "L1b LDS 0.5% in fast-bear [in-sample]": pol((~B) * LOW, const(LOW), pd.Series(np.where(B, 0.5, 1.0), index=D), const(0.25)),
    "N1 DNS off in shared mixed [in-sample]": pol((~B) * LOW, const(LOW), const(1.0), pd.Series(np.where(book.SH == "mixed", 0.0, 0.25), index=D)),
}
res = {}
base = None
for name, p in POL.items():
    t = book.legs(P, p, True)
    r = {"design": book.summ(t, *book.DES), "validation": book.summ(t, *book.VAL)}
    for ep, a, b in book.SH_EPS:
        r[ep] = book.summ(t, pd.Timestamp(a, tz="UTC"), pd.Timestamp(b, tz="UTC"))
    res[name] = r
lines = ["| policy | window | total 1x / 2x % | max DD 1x / 2x | swing % (fills, R) | LDS % (n, R) | DNS % (n, R) |", "|---|---|---|---|---|---|---|"]
for name, r in res.items():
    for w in ("design", "validation", "2026-12 live"):
        x = r[w]
        lines.append(f"| {name} | {w} | {x['pct_1x']:+.2f} / {x['pct_2x']:+.2f} | {x['dd_1x']:.2f} / {x['dd_2x']:.2f} | {x['swing_pct']:+.2f} ({x['swing_fills']}, {x['swing_meanR']}) | {x['lds_pct']:+.2f} ({x['lds_fills']}, {x['lds_meanR']}) | {x['dns_pct']:+.2f} ({x['dns_fills']}, {x['dns_meanR']}) |")
(OUT / "book15.md").write_text("\n".join(lines))
(OUT / "book15.json").write_text(json.dumps(res, default=str))
print("\n".join(lines)[:3800])
