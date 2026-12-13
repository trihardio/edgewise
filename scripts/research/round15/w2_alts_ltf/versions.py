"""Version table (PREREG.md round 1; round 2 versions are appended from ROUND2.md)."""
from __future__ import annotations

V = {
    # F1 BTC-impulse lead-lag
    "V01": dict(fam="F1", tf="15m", k=4, gmin=0.006, etype="E1", H=8, live=0),
    "V02": dict(fam="F1", tf="15m", k=4, gmin=0.006, etype="E2", H=8, live=2),
    "V03": dict(fam="F1", tf="15m", k=4, gmin=0.006, etype="E3", H=8, live=2),
    "V04": dict(fam="F1", tf="15m", k=3, gmin=0.006, etype="E1", H=8, live=0),
    "V05": dict(fam="F1", tf="15m", k=4, gmin=0.006, etype="E1", H=4, live=0),
    "V06": dict(fam="F1", tf="1h", k=3, gmin=0.009, etype="E1", H=4, live=0),
    # F2 volume shock with taker flow
    "V07": dict(fam="F2", kind="c", tf="15m", etype="E1", H=16, live=0),
    "V08": dict(fam="F2", kind="c", tf="15m", etype="E2", H=16, live=4),
    "V09": dict(fam="F2", kind="c", tf="15m", etype="E3", H=16, live=4),
    "V10": dict(fam="F2", kind="f", tf="15m", etype="E1", H=16, live=0),
    "V11": dict(fam="F2", kind="f", tf="15m", etype="E2", H=16, live=4),
    "V12": dict(fam="F2", kind="f", tf="15m", etype="E3", H=16, live=4),
    # F3 dispersion, beta-hedged (fam3.py)
    "V13": dict(fam="F3", rank="mom", etype="E1", H=6),
    "V14": dict(fam="F3", rank="mom", etype="E2", H=6),
    "V15": dict(fam="F3", rank="rev", etype="E1", H=6),
    "V16": dict(fam="F3", rank="fund", etype="E1", H=6),
}

# Round 2 (ROUND2.md)
V.update({
    "V17": {**V["V06"], "H": 8},
    "V18": {**V["V02"], "rank_min": 41},
    "V19": {**V["V01"], "rank_min": 41},
    "V20": {**V["V02"], "vol_in": [0.0]},
    "V21": {**V["V03"], "vol_in": [0.0]},
    "V22": {**V["V01"], "fast_in": [1.0]},
    "V23": {**V["V02"], "be": True},
    "V24": {**V["V02"], "k": 5},
    "V25": {**V["V02"], "gmin": 0.012},
    "V26": {**V["V01"], "gmin": 0.012},
    "V27": {**V["V02"], "side_in": [1.0]},
    "V28": {**V["V10"], "vz": 3},
    "V29": {**V["V11"], "vz": 3},
    "V30": {**V["V15"], "H": 12},
    "V31": {**V["V14"], "H": 12},
})

# Round 2b (ROUND2b.md)
V.update({
    "V32": {**V["V02"], "side_in": [1.0], "vol_in": [0.0]},
    "V33": {**V["V02"], "side_in": [1.0], "fast_in": [1.0]},
    "V34": {**V["V02"], "side_in": [1.0], "vol_in": [0.0], "gmin": 0.012},
})
