import numpy as np
import pandas as pd

from edgewise.backtest import montecarlo as mc
from edgewise.backtest.montecarlo import monte_carlo, scenario, visual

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


# ── scenario model ───────────────────────────────────────────
def test_scenario_is_seeded_and_shares_visual_keys():
    a, b = scenario(R, 1.0, 35, seed=5), scenario(R, 1.0, 35, seed=5)
    assert a == b and a["final"] != scenario(R, 1.0, 35, seed=6)["final"]
    v = visual(R, 1.0, 35)
    assert set(a) == set(v) and a["inputs"]["model"] == "scenario" and v["inputs"] == {"model": "bootstrap"}
    w = len(a["bands"]["p50"])  # runs differ in length: every band, path and the real path is on the same grid or shorter
    assert all(len(p) == w for p in a["paths"]) and len(a["real"]["path"]) == len(R) + 1 <= w
    i = a["inputs"]
    assert i["win_rate"]["p5"] < i["win_rate"]["p50"] < i["win_rate"]["p95"] and i["cost"]["applied"] is False
    assert i["trades"]["p5"] < len(R) < i["trades"]["p95"]
    assert scenario([1.0], 1.0, 35) == {"trades": 1, "runs": 0}


def test_scenario_costs_only_hurt():
    free, costly = scenario(R, 1.0, 35, cost_r=0.0, seed=3), scenario(R, 1.0, 35, cost_r=0.3, seed=3)
    assert costly["inputs"]["cost"]["applied"] is True
    assert costly["final"]["p50"] <= free["final"]["p50"] and costly["p_loss_pct"] >= free["p_loss_pct"]


def test_scenario_one_sided_trades_fall_back_to_bootstrap():
    assert scenario([1.0, 2.0, 0.5], 1.0, 35, runs=200)["runs"] == 200
    assert scenario([-1.0, -2.0, -0.5], 1.0, 35, runs=200)["final"]["p50"] < 0


def test_block_model_keeps_streaks_and_every_report_checks_independence():
    # 40 losses then 40 wins: a single-trade shuffle breaks the losing streak, blocks keep part of it
    r = [-1.0] * 40 + [1.5] * 40
    single = mc.visual(r, 1.0, 30, runs=500, seed=3)
    blocks = mc.visual(r, 1.0, 30, runs=500, seed=3, block=True)
    assert blocks["inputs"] == {"model": "block", "block": mc.block_len(80)}
    assert blocks["dd"]["p50"] > single["dd"]["p50"]
    assert single["independence"]["independent"] is False and "streaks" in single["independence"]["note"]
    rng = np.random.default_rng(5)
    assert mc.visual(list(rng.standard_normal(200)), 1.0, 30, runs=200)["independence"]["independent"]
    assert mc.visual([1.0, -1.0] * 5, 1.0, 30, runs=200)["independence"] is None  # under 30 trades
