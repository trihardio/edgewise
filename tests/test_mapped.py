"""Tables mapped from a file (D-227): equal to what was saved, and a write never reaches the file."""
import numpy as np
import pandas as pd

from lemma.core import mapped


def test_tables_come_back_equal_and_the_file_never_changes(tmp_path):
    days = pd.date_range("2026-01-01", periods=300, tz="UTC")
    rng = np.random.default_rng(1)
    wide = pd.DataFrame(rng.normal(size=(300, 40)), index=days, columns=[f"T{i}" for i in range(40)])
    obj = {"wide": wide, "mask": wide > 0, "names": {"T1": "Bank"}, "words": pd.Series(["a", None, "c"]), "raw": np.arange(7), "none": None}
    f = tmp_path / "t.bin"
    mapped.dump(obj, f)
    before = f.read_bytes()
    got = mapped.load(f)
    for k in ("wide", "mask"):
        pd.testing.assert_frame_equal(got[k], obj[k], check_freq=False)
    pd.testing.assert_series_equal(got["words"], obj["words"])
    assert (got["raw"] == obj["raw"]).all() and got["names"] == obj["names"] and got["none"] is None
    got["wide"].iloc[0, 0] = 99.0
    got["raw"][0] = 99
    assert f.read_bytes() == before and mapped.load(f)["wide"].iloc[0, 0] == wide.iloc[0, 0]
    assert list(tmp_path.iterdir()) == [f]
