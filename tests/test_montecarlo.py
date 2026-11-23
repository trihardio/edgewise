import numpy as np
import pandas as pd

from edgewise.backtest.montecarlo import monte_carlo, visual

R = [2.0, -1.0, -1.0, 1.5, -1.0, 3.0, -1.0, -1.0] * 5


def test_gate_figures_unchanged_by_the_move():
    """The original improve.py algorithm, inline: the gate number in old vault reports must still reproduce."""
    vals = np.asarray(R)
    sims = np.random.default_rng(11).choice(vals, size=(2000, len(vals)), replace=True)
    eq = np.cumprod(1 + sims / 100, axis=1)
    peak = np.maximum.accumulate(np.concatenate([np.ones((2000, 1)), eq], axis=1), axis=1)[:, 1:]
    dd = (1 - eq / peak).max(axis=1) * 100
    mc = monte_carlo(pd.Series(R), risk_pct=1.0)
    assert mc["dd95_pct"] == np.percentile(dd, 95) and mc["dd50_pct"] == np.percentile(dd, 50)
    assert mc["p_loss_pct"] == (eq[:, -1] < 1).mean() * 100


def test_visual_matches_gate_and_is_ordered():
    mc, v = monte_carlo(pd.Series(R), 1.0), visual(R, 1.0, dd_limit=35)
    assert v["dd"]["p95"] == mc["dd95_pct"] and v["p_loss_pct"] == mc["p_loss_pct"]
    for i in range(len(R) + 1):
        b = [v["bands"][k][i] for k in ("p5", "p25", "p50", "p75", "p95")]
        assert b == sorted(b)
    # the real path compounds 1% per R in the order given
    assert v["real"]["path"][1] == 2.0 and v["real"]["path"][2] == round((1.02 * 0.99 - 1) * 100, 3)
    assert 0 <= v["real"]["dd_rank_pct"] <= 100


def test_visual_needs_two_trades():
    assert visual([1.0], 1.0, 35) == {"trades": 1, "runs": 0}
    assert visual([], 1.0, 35) == {"trades": 0, "runs": 0}


def test_level_hits_count_runs_at_or_past_the_limit():
    v = visual(R, 10.0, dd_limit=35, levels=[("low", 0.0), ("mid", 20.0), ("never", 1000.0)])
    dds = [d for _, d in v["points"]]
    hits = {lv["label"]: lv["hit_pct"] for lv in v["levels"]}
    assert hits["low"] == 100 and hits["never"] == 0
    assert abs(hits["mid"] - sum(d >= 20 for d in dds) / len(dds) * 100) < 0.2  # points are rounded to 3 dp
