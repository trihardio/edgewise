"""Summary of december_replay.parquet: ledger vs 1h history replay, exits, and the A conditions on those days."""
import lib  # noqa: F401
import numpy as np
import pandas as pd
from lib import EXITS, OUT


def line(name, r):
    r = np.asarray(r, float)
    if len(r) == 0:
        return f"{name}: 0"
    se = r.std(ddof=1) / np.sqrt(len(r)) if len(r) > 1 else float("nan")
    return f"{name}: n {len(r)} win {100 * (r > 0).mean():.0f}% R {r.mean():+.3f} (se {se:.3f})"


d = pd.read_parquet(OUT / "december_replay.parquet")
out = [f"trades {len(d)}; replayed (Binance) {int(d['note'].isna().sum()) if 'note' in d else len(d)}; "
       f"filled in 1h replay {int(d['filled'].fillna(False).sum())}"]
f = d[d["filled"].fillna(False).astype(bool)]
for side in ("long", "short"):
    s, fs = d[d.side == side], f[f.side == side]
    out.append(line(f"{side} ledger (all)", s["led_r"]))
    out.append(line(f"{side} ledger (replay-filled)", fs["led_r"]))
    for e in EXITS:
        out.append("   " + line(f"{side} replay {e}", fs[f"{e}_r1"]))
    for lv, g in fs.groupby("level"):
        out.append("   " + line(f"{side} {lv} ledger", g["led_r"]) + " | " + line("replay prot", g["prot_r1"]))
    for m, g in fs.groupby(fs["met"] == 6):
        out.append("   " + line(f"{side} met6={m} ledger", g["led_r"]) + " | " + line("replay prot", g["prot_r1"]))
    gate = s["btc_up"] if side == "long" else s["btc_dn"]
    brd = (s["breadth"] > 0.6) if side == "long" else (s["breadth"] < 0.4)
    out.append(f"   {side}: A1 btc gate open on {int(gate.sum())} of {len(s)}; breadth gate open on {int(brd.sum())}; "
               f"breadth range {s['breadth'].min():.2f}-{s['breadth'].max():.2f}; btc_up {int(s['btc_up'].sum())} btc_dn {int(s['btc_dn'].sum())}")
agree = (np.sign(f["led_r"]) == np.sign(f["prot_r1"])).mean()
out.append(f"sign agreement ledger vs replay prot: {100 * agree:.0f}%; corr {np.corrcoef(f['led_r'], f['prot_r1'])[0, 1]:.2f}")
print("\n".join(out))
(OUT / "december_report.txt").write_text("\n".join(out) + "\n")
