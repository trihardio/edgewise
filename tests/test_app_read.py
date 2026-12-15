"""app.read: bots may read the API by GET under /api/ only, never start a bot run, and long answers are cut."""
import pytest

from edgewise.core import app_read


@pytest.mark.parametrize("raw,want", [("/api/quant/meta", "/api/quant/meta"), ("quant/meta", "/api/quant/meta"),
                                      ("/quant/models?asset=DXY", "/api/quant/models?asset=DXY")])
def test_paths_normalise(raw: str, want: str) -> None:
    assert app_read.check_path(raw) == want


@pytest.mark.parametrize("bad", ["http://evil.example/api/x", "/api/bots/research/stream", "/api/bots",
                                 "/api/../etc/passwd", "/api/agents"])
def test_paths_refused(bad: str) -> None:
    with pytest.raises(ValueError):
        app_read.check_path(bad)


def test_shrink_keeps_newest_of_a_series_and_first_of_a_ranking() -> None:
    n = app_read.KEEP + 5
    series = app_read.shrink({"series": [[i, i * 2] for i in range(n)]})["series"]
    assert series[0] == "[5 older items left out]" and series[-1] == [n - 1, (n - 1) * 2] and len(series) == app_read.KEEP + 1
    bars = app_read.shrink([{"t": i, "c": i} for i in range(n)])
    assert bars[-1] == {"t": n - 1, "c": n - 1}
    ranked = app_read.shrink([{"symbol": f"S{i}"} for i in range(n)])
    assert ranked[0] == {"symbol": "S0"} and ranked[-1] == "[5 more items left out]"
    assert app_read.shrink([1, 2, 3]) == [1, 2, 3]


def test_cut_marks_the_rest() -> None:
    out = app_read.cut("x" * 50, 10)
    assert out.startswith("x" * 10) and "40 more characters" in out
    assert app_read.cut("short", 10) == "short"
