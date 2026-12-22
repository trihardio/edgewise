import hashlib, json
from datetime import datetime, timezone
from dataclasses import asdict
import lib, x2
H = lib.HERE
assert not (H / "FREEZE.md").exists()
v1 = {"name": "X2-p1d", "size": "tilt_S"}
vers = {"v0": {"name": "X2-v0"}, "v1": v1, "v2": v1, "v3": v1,
        "v4": {"name": "X2-p4f", "size": "tilt_S", "p": {"be_r": 1.5}},
        "v5": {"name": "X2-p5d", "size": "tilt_S", "p": {"be_r": 1.5, "part_r": 1.25}}}
def params(spec):
    d = asdict(x2.P(**{**spec.get("p", {}), "name": spec["name"]})); d.pop("extra"); return {**d, "size": spec.get("size")}
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
files = ["core.py", "lib.py", "x2.py", "x1.py", "listing.py", "gates.py", "params.py", "passrun.py", "validate.py",
         "final.py", "check.py", "../../round16/p2_data/universe.csv", "../../round16/p2_data/pit_rank.parquet"]
block = json.dumps({"versions": vers, "full_parameters": {k: params(v) for k, v in vers.items()},
                    "sha256": {f: sha(H / f) for f in files},
                    "round16_original_sha256": {f: sha(H.parents[1] / "round16/p2_crypto" / f) for f in files if (H.parents[1] / "round16/p2_crypto" / f).is_file()}}, indent=1)
(H / "FREEZE.md").write_text(f"""# FREEZE: Crypto Listing Decay Short (X2), final read
Written {datetime.now(timezone.utc).isoformat()}, before any entry on or after 2024-07-01 was computed for v1..v5.
Round 7 already saw v0 on about this window (+0.201R, 239 trades, narrower universe).

Window: entries 2024-07-01 00:00 UTC to the panel end (bars end 2026-11-30). One read, v0..v5.
Size tilt_S: risk weight 1.3 if stop <= 15% of entry, 0.7 if > 24%, else 1.0. v2 = v3 = v1 (passes 2, 3 found nothing).

## Pass rule
1. "p5d better than v0": demo account, 0.25% risk, 1x cost: return a year >= v0 x 1.05 with max drawdown not above v0,
   OR drawdown 5 points lower with return not below v0; and trades >= 0.8 x v0. Otherwise the answer is NO.
2. p5d passes the paper route only if every item of validate.paper_route is true (controls gated: random and shift;
   the month-matched control and the 10-seed controls are reported, not gated). Grade B: validate.grade_b.
A failed read is reported as failed; the window is then spent.

```json
{block}
```
sha256 of the JSON block: `{hashlib.sha256(block.encode()).hexdigest()}`
""")
print("frozen")
