"""Round 12, Part A: the IHSG conformal bands replayed on the brief context and on the saved briefs (reported, not used
to choose). Run: .venv/bin/python scripts/research/brief_r12/ihsg_live.py > scripts/research/brief_r12/ihsg_live_out.txt"""
import glob
import json
from pathlib import Path

import pandas as pd

from edgewise.brief import build

ctx = build.Context.load()
bd, ix = ctx.bands, ctx.index
nl, nh = ix["low"].shift(-1), ix["high"].shift(-1)
def held(k, suf=""):
    lo, hi = bd[f"low{k}{suf}"], bd[f"high{k}{suf}"]
    ok = lo.notna() & nl.notna() & nh.notna()
    return ((nl >= lo) & (nh <= hi))[ok]
for k in (50, 80):
    a, m = held(k), held(k, "_model")
    w = ((bd[f"high{k}"]-bd[f"low{k}"])/(bd[f"high{k}_model"]-bd[f"low{k}_model"]))[a.index]
    print(f"ctx {k}%: n={len(a)} {a.index[0].date()}..{a.index[-1].date()} adjusted {a.mean():.3f} model {m.mean():.3f} width x{w.mean():.3f}")
    last = a.index[-250:]
    print(f"   last 250: adjusted {a[last].mean():.3f} model {m[last].mean():.3f}")
# saved briefs written before the next open (live forecasts)
days = []
for p in sorted(glob.glob("data/briefs/20*.json")):
    b = json.loads(Path(p).read_text()); day = pd.Timestamp(b["date"]); built = pd.Timestamp(b["built_at"])
    if day not in ctx.dates: continue
    i = ctx.row(day)
    if i + 1 >= len(ctx.dates): continue
    nxt = (ctx.dates[i+1] + pd.Timedelta("09:00:00")).tz_localize("Asia/Jakarta")
    days.append((day, built < nxt))
for k in (50, 80):
    a, m = held(k), held(k, "_model")
    for label, sel in (("all saved", [d for d, _ in days]), ("written before open", [d for d, f in days if f])):
        sel = [d for d in sel if d in a.index]
        print(f"briefs {label} {k}%: n={len(sel)} adjusted {int(a[sel].sum())}/{len(sel)} model {int(m[sel].sum())}/{len(sel)}")
print("q now", {k: round(float(((bd[f'high{k}']-bd[f'low{k}'])/(bd[f'high{k}_model']-bd[f'low{k}_model'])).iloc[-1]),3) for k in (50,80)})
print(bd.iloc[-1].round(1).to_dict())
