"""Failed-bounce: the live module against the reviewer's engine on the same bars, then the test fixture.
Run: python heavy.py python wiring_rotation/parity_bounce.py"""
import copy
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

R19 = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(R19 / "review_rescue_crypto"), str(R19.parents[2] / "src")]
import eng

from edgewise.forwardtest import bounce_short as bs

D = eng.load()
H0, syms, b = int(eng.T0.timestamp() // 3600), D["syms"], D["b"]
O, F = D["O"], D["F"]
days = pd.date_range(eng.T0, periods=len(D["QV"]), freq="D")
rank = bs.ranks(pd.DataFrame(D["QV"], days, syms))
C4 = pd.DataFrame(D["C4"], H0 + 4 * np.arange(len(D["C4"])), syms)
rsi, E = eng.indicators(D["C4"], (200,))
rk = eng.ranks(D["QV"], skip=b)
hs, js, rs = eng.signals(D["C4"], rsi, E[200], rk)
fire = {s: bs.fires(C4[s].loc[C4[s].first_valid_index():C4[s].last_valid_index()]) for s in syms if C4[s].notna().any()}
mine = {}
for s, f in fire.items():
    for h in f.index[f.to_numpy()]:
        r = rank[s].get(pd.Timestamp(((h + 4) // 24 - 1) * 86400, unit="s", tz="UTC")) if s in rank else None
        if r is not None and r <= bs.TOP:
            mine.setdefault(h + 4 - H0, []).append((s, float(r)))
want = {}
for h, j, r in zip(hs, js, rs):
    want.setdefault(int(h), []).append((syms[j], float(r)))
a, w = {(h, s) for h, v in mine.items() for s, _ in v}, {(h, s) for h, v in want.items() for s, _ in v}
print("signals, full history: engine", len(w), "module", len(a), "in both", len(a & w))


def replay(sig, start, end, sub=None):
    L = copy.deepcopy(bs.BLANK)
    for h in range(start, end + 1):
        found = sorted(sig.get(h, []), key=lambda x: x[1])
        if not L["shorts"] and not found:
            continue
        now = (H0 + h) * 3600.0
        names = [p["sym"] for p in L["shorts"]]
        px = {s: float(O[h, syms.index(s)]) for s in {*names, bs.BTC, *(s for s, _ in found)} if np.isfinite(O[h, syms.index(s)])}
        st = {s: [{"fundingTime": now * 1000, "fundingRate": F[h, syms.index(s)]}] for s in {*names, bs.BTC}}
        gone = {s for s in names if h >= D["last"][syms.index(s)]}
        bs.look(L, H0 + h, px, {s: {H0 + h: px[s]} for s in names if s in px}, st, gone, now)
        L["last"] = now
        bs.enter(L, H0 + h, H0 + h, found, px, now)
    return L


end = int(np.flatnonzero(np.isfinite(O[:, b]))[-1])
bs.HALT = 1e9
start = 0
L = replay({h: v for h, v in mine.items()}, start, end)
r, t, _ = eng.run(D, (hs, js, rs), btc_fund=True, start=start)
got = {(x["symbol"][8:-2], round(x["opened"] / 3600) - H0): x for x in L["trades"]}
exp = {(x.sym, x.h0): x for x in t.itertuples()}
both = got.keys() & exp.keys()
diff = [abs(got[k]["pnl_pct"] / 100 - exp[k].ret) for k in both]
print("trades from 2020: engine", len(exp), "module", len(got), "in both", len(both), "largest difference in a trade's return", max(diff),
      "same close hour", sum(round(got[k]["closed"] / 3600) - H0 == exp[k].h1 for k in both))
print("final equity: engine", (1 + r).prod(), "module", L["equity"] / 1e5, eng.stat(r))

# signals from only the last 1,000 closes, as live, on every 4-hour close of the last 200 days
miss = tot = extra = 0
for h in range(end // 4 * 4 - 200 * 24, end // 4 * 4 + 1, 4):
    top = [s for s, _ in rank.loc[days[h // 24 - 1]].pipe(lambda x: x[x <= 40]).items()]
    cl = {}
    for s in top:
        x = C4[s].loc[:H0 + h - 4]
        x = x.loc[x.first_valid_index():]
        cl[s] = x.tail(1000)
    g = [s for s, _ in bs.signals(cl, rank, H0 + h)]
    e = [s for s, _ in want.get(h, [])]
    tot, miss, extra = tot + len(e), miss + len(set(e) - set(g)), extra + len(set(g) - set(e))
    assert set(g) != set(e) or g == e, (h, g, e)
print("signals from 1,000 closes, last 200 days: engine", tot, "missed", miss, "extra", extra)

# fixture: the 20 days with most stops in the last two years, started flat
best = max(range(end // 24 * 24 - 700 * 24, end // 24 * 24 - 31 * 24, 24 * 5), key=lambda s: ((t.why == "stop") & (t.h0 > s) & (t.h1 < s + 20 * 24)).sum())
s0, s1 = best, best + 20 * 24
r, t, _ = eng.run(D, (hs, js, rs), btc_fund=True, start=s0, end=s1)
print("fixture from", days[s0 // 24], "trades", t.why.value_counts().to_dict())
top = rank.iloc[s0 // 24 - 1:s1 // 24 + 1]
names = sorted(top.columns[(top <= 40).any()])
cl = C4[names].loc[H0 + s0 - 4 * 1000:H0 + s1].astype("f4")
traded = sorted({*t.sym, *{s for h in range(s0, s1 + 1) for s, _ in want.get(h, [])}, bs.BTC})
near = np.flatnonzero(np.nanmax(D["QV"][s0 // 24 - 30:s1 // 24 + 1], axis=0) > 2e6)
ix = [syms.index(s) for s in traded]
sig = {str(H0 + h): [s for s, _ in v] for h, v in want.items() if s0 <= h <= s1}
np.savez_compressed(R19.parents[2] / "tests/fixtures/round19/bounce_short.npz", hour0=H0 + s0, close=cl.to_numpy(), close_hour=cl.index.to_numpy(),
                    names=np.array(names), qv=D["QV"][s0 // 24 - 30:s1 // 24 + 1][:, near], qv_names=np.array(syms)[near],
                    opens=O[s0:s1 + 1, ix], fund=F[s0:s1 + 1, ix], traded=np.array(traded),
                    want=json.dumps({"signals": sig, "trades": [[x.sym, int(x.h0) + H0, int(x.h1) + H0, x.why, float(x.ret)] for x in t.itertuples()],
                                     "equity": float((1 + r).prod())}))
print("fixture KB", (R19.parents[2] / "tests/fixtures/round19/bounce_short.npz").stat().st_size // 1024)
