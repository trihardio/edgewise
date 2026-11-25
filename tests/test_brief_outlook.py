"""IHSG outlook view (brief/outlook.py): no look-ahead, and a compact JSON-safe shape."""

import json

import numpy as np
import pandas as pd
from test_brief import DAYS, N, _ctx, _same

from edgewise.brief import outlook


def _with_opens(ctx):
    """The synthetic composite has no usable open: give it one built from that day's and earlier bars only."""
    ix = ctx.index
    ix["open"] = ix["close"].shift(1).clip(lower=ix["low"], upper=ix["high"])
    return ctx


def test_outlook_for_a_day_does_not_change_when_later_data_exists(tmp_path, monkeypatch):
    k = 280
    a, b = _with_opens(_ctx(tmp_path, monkeypatch, k + 1)), _with_opens(_ctx(tmp_path, monkeypatch, N))
    fa, fb = outlook.frame(a), outlook.frame(b)
    pd.testing.assert_frame_equal(fa.iloc[:k], fb.iloc[:k])  # every earlier row, outcomes included
    known = [c for c in fa.columns if not c.startswith(("y_", "m_"))]
    pd.testing.assert_series_equal(fa[known].iloc[k], fb[known].iloc[k])  # what 16:30 on day k knows
    cut, full = outlook.outlook_view(a, k), outlook.outlook_view(b, k)
    assert cut is not None and cut["date"] == DAYS[k].date().isoformat()
    assert cut["open_habit"]["sessions"] > 0 and cut["morning"]["follow_night_close"]["sessions"] > 0
    _same(cut, full)


def test_outlook_is_json_safe_and_every_rate_has_its_sample(tmp_path, monkeypatch):
    ctx = _with_opens(_ctx(tmp_path, monkeypatch, N))
    assert outlook.outlook_view(ctx, 50) is None  # too little history: no view rather than a thin one
    v = outlook.outlook_view(ctx, N - 1)
    json.dumps(v, allow_nan=False)
    assert {"date", "verdict", "base", "range", "regime", "direction_at_close", "morning", "open_habit",
            "not_tested", "source"} <= set(v)
    assert v["direction_at_close"]["edge"] is False and v["not_tested"]

    def walk(x):
        if isinstance(x, dict):
            if any("rate" in k and x[k] is not None for k in x):
                assert "sessions" in x, x
            for y in x.values():
                walk(y)
        elif isinstance(x, list):
            for y in x:
                walk(y)
        else:
            assert x is None or isinstance(x, (str, int, float, bool)) and not isinstance(x, np.generic), type(x)

    walk(v)
