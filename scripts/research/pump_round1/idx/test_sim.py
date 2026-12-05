"""Check sim.py against the app engine (engine.run) on stocks with no locked bar: same trades, same R and pct."""
import sys, tempfile, textwrap
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import numpy as np
from data import load_panel
from panel import build
from sim import Cost, Exit, simulate
from edgewise.backtest import engine
from edgewise.strategies.spec import load_spec

G = build()
P = load_panel()
nolock = [s for i, s in enumerate(G.syms) if len(P[s]) > 2000 and not (G.lock_up[G.sid == i].any() or G.lock_dn[G.sid == i].any())]
print("stocks without any locked bar:", len(nolock), nolock[:8])
use = nolock[:25]

def spec_yaml(manage: str, tmax: int) -> str:
    man = {"plain": "", "be": "manage: {breakeven_at_r: 1}", "part_be": "manage: {partials: [{at_r: 1, pct: 50}], breakeven_at_r: 1}",
           "lock": "manage: {breakeven_at_r: 1, lock: [{at_r: 2, to_r: 1}]}"}[manage]
    return textwrap.dedent(f"""
    name: t
    market: idx
    symbols: [IDX:BBRI]
    timeframe: 1d
    start: 2009-01-01
    long:
      rules: ["close / prev(close, 1) - 1 >= 0.04"]
    exit:
      stop: {{type: percent, value: 8}}
      target: {{type: none}}
      time_stop_bars: {tmax}
      exit_when: "close < prev(low, 1)"
      {man}
    risk: {{initial_equity: 100000000000, risk_per_trade_pct: 1.0, max_position_pct: 100}}
    costs: {{buy_fee_pct: 0.15, sell_fee_pct: 0.25, slippage_bps: 10, lot_size: 0}}
    """)

bad = 0; tot = 0
for manage in ("plain", "be", "part_be", "lock"):
    p = Path(tempfile.mkdtemp(dir="/private/tmp/claude-501/s/253612911522/scratchpad")) / "t.yaml"
    p.write_text(spec_yaml(manage, 10))
    spec = load_spec(str(p))
    mism = n = 0
    for s in use:
        sid = G.syms.index(s)
        res = engine.run(spec, P[s], s).trades
        m = np.flatnonzero(G.sid == sid)
        cand = m[(G.ret[m] >= 0.04) & (np.arange(len(m)) >= 20)]
        o = simulate(G, cand, Exit(stop=("pct", 0.08), rules=("lowbreak",), tmax=10, manage=manage), Cost(tick=False))
        trades, last = [], -1
        for k in range(len(cand)):
            if o["ok"][k] and last < o["e"][k]:
                trades.append((o["e"][k], o["x"][k], o["r"][k], o["pct"][k])); last = o["x"][k]
        # engine trades: entry date -> compare
        if res.empty:
            n += len(trades); mism += len(trades); continue
        eng = [(m[0] + int(P[s].index.get_loc(r.entry_time)), r.r, r.pnl / (r.entry * r.qty) * 100) for r in res.itertuples()]
        mine = {int(a): (b, c, d) for a, b, c, d in trades}
        eng = [x for x in eng if x[0] - m[0] > 21]
        for ei, r, pc in eng:
            n += 1
            if ei not in mine or abs(mine[ei][1] - r) > 1e-6 or abs(mine[ei][2] - pc) > 1e-6:
                mism += 1
                if mism <= 2:
                    print("  mismatch", manage, s, ei - m[0], "engine r", round(r, 4), "mine", mine.get(ei))
        n += max(0, len(mine) - len(eng)) * 0
        extra = len(set(mine) - {e[0] for e in eng})
        mism += extra; n += extra
        if extra and manage == 'plain':
            ex_ = sorted(set(mine) - {e[0] for e in eng})
            print('  extra mine', s, [(int(e - m[0]), mine[e][0] if False else None) for e in ex_][:3], 'engine entries near', [int(e[0]-m[0]) for e in eng if abs(e[0]-ex_[0])<8])
    print(f"{manage}: {n} trades compared, {mism} mismatches")
