"""Round 1 versions (PREREG.md). Round 2 versions are appended by round2.py and saved in out/versions_round2.json."""
X1 = {"S_atr": 0.75, "S_min": 0.003, "tR": 2.0, "be": False}


def _v(i, fam, side, entry, z, hold, k=0.0, **kw):
    d = {"id": f"V{i:02d}", "fam": fam, "side": side, "entry": entry, "z": z, "k": k, "hold": hold, **X1}
    if fam == "F3c" and entry == "E2":
        d["valid"] = 120
    d.update(kw)
    return d


ROUND1 = [
    _v(1, "F1", 1, "E1", 4, 240, 1.5), _v(2, "F1", 1, "E2", 4, 240, 1.5), _v(3, "F1", 1, "E3", 4, 240, 1.5),
    _v(4, "F1", -1, "E1", 4, 240, 1.5), _v(5, "F1", -1, "E2", 4, 240, 1.5), _v(6, "F1", -1, "E3", 4, 240, 1.5),
    _v(7, "F2", 1, "E1", 2.0, 240), _v(8, "F2", 1, "E2", 2.0, 240), _v(9, "F2", 1, "E3", 2.0, 240),
    _v(10, "F2", -1, "E1", 2.0, 240), _v(11, "F2", -1, "E2", 2.0, 240), _v(12, "F2", -1, "E3", 2.0, 240),
    _v(13, "F3c", 1, "E1", 2.0, 480), _v(14, "F3c", 1, "E2", 2.0, 480),
    _v(15, "F3c", -1, "E1", 2.0, 480), _v(16, "F3c", -1, "E2", 2.0, 480),
    _v(17, "F3f", 1, "E1", 2.0, 240), _v(18, "F3f", 1, "E2", 2.0, 240),
    _v(19, "F3f", -1, "E1", 2.0, 240), _v(20, "F3f", -1, "E2", 2.0, 240),
]
