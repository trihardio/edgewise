"""core/files.py: a file somebody reads is replaced in one step."""
import os

import pytest

from lemma.core import files


def test_a_reader_with_the_file_open_on_windows_only_delays_the_swap(tmp_path, monkeypatch):
    path, swap, refused = tmp_path / "a.json", os.replace, []

    def busy(a, b):
        if len(refused) < 2:
            refused.append(1)
            raise PermissionError("in use by another process")
        swap(a, b)

    path.write_text("old", encoding="utf-8")
    monkeypatch.setattr(files.time, "sleep", lambda s: None)
    monkeypatch.setattr(files.os, "replace", busy)
    files.replace_text(path, "new\r\n")
    assert path.read_bytes() == b"new\r\n" and list(tmp_path.iterdir()) == [path]
    refused.clear()
    monkeypatch.setattr(files.os, "replace", lambda a, b: (_ for _ in ()).throw(PermissionError()))
    with pytest.raises(PermissionError):
        files.replace_text(path, "newer")
    assert path.read_bytes() == b"new\r\n" and list(tmp_path.iterdir()) == [path]  # the old one whole, nothing left behind
