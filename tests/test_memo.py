from edgewise.core import memo


def test_kept_until_a_file_changes(tmp_path):
    calls = []

    def answer():
        return memo.kept("test-memo", memo.stamp((tmp_path, "*.json")), lambda: calls.append(1) or len(calls))

    (tmp_path / "a.json").write_text("1", encoding="utf-8")
    assert (answer(), answer()) == (1, 1)
    (tmp_path / "a.json").write_text("22", encoding="utf-8")  # changed
    assert answer() == 2
    (tmp_path / "b.json").write_text("3", encoding="utf-8")  # added
    assert answer() == 3
    (tmp_path / "b.json").unlink()  # removed
    assert answer() == 4


def test_an_unfinished_answer_is_not_kept():
    calls = []
    for _ in range(2):
        memo.kept("test-memo-running", 0, lambda: calls.append(1), keep=lambda _: False)
    assert len(calls) == 2
