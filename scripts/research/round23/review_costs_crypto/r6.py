"""Flow v2 on dates before the lab's window: September 2020 to December 2021, fills at the 00:00 open."""
import os, sys; sys.dont_write_bytecode = True; sys.path[:0] = ["scripts/research/round19/review_flowbook", "scripts/research/round23/review_costs_crypto"]
from rv import *
import importlib; r5 = importlib.import_module("r5")
w = pd.read_parquet("scripts/research/round21/vetoes/data/flow_w.parquet").reindex(index=idx, columns=cols).fillna(0).astype(float); s = voltarget(w)[0].shift(1).fillna(0).to_numpy()
p = px("open"); ret = np.nan_to_num(np.vstack([p[1:] / p[:-1] - 1, np.zeros(len(cols))])); al = P["open"].notna().to_numpy(); net = ret - np.nan_to_num(P["fpnl"].to_numpy()); s = np.where(al, s, 0); from edgewise.forwardtest.crash_net import meme
hi = np.array([5e-4 + (1e-2 if meme(c) else 0) if meme(c) else x for c, x in zip(cols, SC)]); ix = idx.tz_localize(None)
for a, z in (("2020-10-01", "2021-12-31"), ("2022-01-01", "2023-12-31"), ("2024-01-01", "2026-11-30")):
    f, e = ix.searchsorted(pd.Timestamp(a)), ix.searchsorted(pd.Timestamp(z)) + 1
    for nm, c in (("memes 1%", hi), ("memes .15%", SC)):
        for m in (1, 2):
            sm = lambda g, ed: pd.Series(r5.sim(s[:e], ret[:e], net[:e], al[:e], c * m, g, ed, f), ix[f:e]); o = sm(np.full(s.shape, .002), 0); ex = sm(np.zeros(s.shape), 0); g = {x: sm(r5.gp(s, ret, al, c * m, x), 1) for x in (.05, .10)}
            print(a, nm, f"{m}x old {r5.S(o)}", *(f"| {x}: {r5.S(v)} gain {r5.gain(v, o)}, over exact {r5.gain(v, ex)}" for x, v in g.items()), flush=True)
