"""Step 4: the ONE holdout look, for the frozen replication version L4 (frozen-L4.json). Same code path as design.

Refuses to run if looks.json already records a look at L4 or two looks for the family. Computes only L4.
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import knlib as L  # noqa: E402
import run_design as D  # noqa: E402

O = L.OUT
VID = "L4"


def main():
    fz = json.loads((O / f"frozen-{VID}.json").read_text())
    v = D.VID[VID]
    assert fz["version"] == VID and fz["rule"] == {k: v[k] for k in ("types", "off", "hold", "stop", "slip")}, "frozen rule differs"
    lf = O / "looks.json"
    lk = json.loads(lf.read_text())
    assert not any(x["version"] == VID for x in lk["looks"]) and len(lk["looks"]) < 2, "look already taken"
    lk["looks"].append(dict(version=VID, frozen_file=f"frozen-{VID}.json", started_utc=pd.Timestamp.now(tz="UTC").isoformat()))
    lf.write_text(json.dumps(lk, indent=1))
    ev, res, tr, uni, cc = D.run(True, [v])
    s = res[0]
    tr.to_csv(O / "holdout_trades.csv", index=False)
    (O / "holdout_result.json").write_text(json.dumps(dict(frozen=fz, result=s), indent=1, default=str))
    (O / "holdout_table.md").write_text(D.table(res) + "\n")
    lk["looks"][-1].update(finished_utc=pd.Timestamp.now(tz="UTC").isoformat(), passed=bool(s["pass"]), fails=s["fails"])
    lf.write_text(json.dumps(lk, indent=1))
    print(D.table(res))


if __name__ == "__main__":
    main()
