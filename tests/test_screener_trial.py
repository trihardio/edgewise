"""Signals on trial (screener/trial.py): recorded with each decision, measured by the loop, never scored or weighted."""

import numpy as np
import pandas as pd

from lemma.screener import learn, trial


def _bars(n: int = 320, seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    close = 100 * np.exp(np.cumsum(rng.normal(0, 0.02, n)))
    idx = pd.date_range("2024-01-01", periods=n, freq="D", tz="UTC")
    return pd.DataFrame({"open": close * 0.995, "high": close * 1.01, "low": close * 0.985, "close": close,
                         "volume": rng.uniform(1e5, 2e5, n)}, index=idx)


def test_flags_are_bools_and_use_only_past_bars():
    df = _bars()
    ctx = {"market": "crypto"}
    for side in ("long", "short"):
        at_250 = trial.flags(df.iloc[:250], side, ctx)
        assert at_250 and all(isinstance(v, bool) for v in at_250.values())
        later = df.copy()
        later.iloc[250:, :4] *= 3  # the future changes: the decision on bar 249 must not
        assert trial.flags(later.iloc[:250], side, ctx) == at_250


def test_a_broken_or_inapplicable_trial_is_left_out(monkeypatch):
    def boom(df, side, ctx):
        raise RuntimeError("bad data")

    monkeypatch.setitem(trial.TRIALS, "boom", boom)
    monkeypatch.setitem(trial.TRIALS, "na", lambda df, side, ctx: None)
    out = trial.flags(_bars(), "long", {})
    assert "boom" not in out and "na" not in out and "rsi_extreme" in out
    assert trial.flags(_bars(5), "long", {}) == {} or all(isinstance(v, bool) for v in trial.flags(_bars(5), "long", {}).values())


def _entry(i: int, r: float, flag: bool) -> dict:
    return {"id": str(i), "symbol": "X", "side": "long", "t": i, "tier": "watch", "market": "crypto", "strategy": None,
            "grade": None, "confirmations": {"trend": True}, "trial": {"demo": flag},
            "plan": {"entry": 1}, "outcome": {"r": r, "result": "target" if r > 0 else "stop", "net": True}}


def test_lift_is_measured_but_never_moves_a_weight(tmp_path):
    entries = [_entry(i, 1.0, True) for i in range(40)] + [_entry(100 + i, -1.0, False) for i in range(40)]
    st = learn.stats(entries)
    assert st["trial"]["demo"]["lift"] == 2.0 and st["trial"]["demo"]["true"]["n"] == 40
    out = learn.update_weights(entries, {"trend": 1.5}, path=tmp_path / "w.json")
    assert set(out["weights"]) == {"trend"}  # a trial signal has no weight to move, however good it looks
    assert "Signals on trial" in learn._render(entries, st, [])


def test_old_journal_lines_without_trial_still_work():
    e = _entry(1, 1.0, True)
    del e["trial"]
    assert learn.stats([e])["trial"] == {}
