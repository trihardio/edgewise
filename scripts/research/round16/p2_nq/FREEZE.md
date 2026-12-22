# FREEZE: phase 2 index futures, versions v0..v5 (written 2026-12-21T17:59Z, after pass 5, before any validation run)

Parameter dicts are deltas on the v0 rule: S1 = W1 I1g3 via `s1.run` / `im2.run` (empty dict = I1g3 exactly);
S2 = W1 O1g4 via `orb2.run` (empty dict = O1g4 exactly; S2 is a **candidate, not a finalist**).
- S1: no pass counted, so v1 = v2 = v3 = v4 = v5 = v0.
- S2: pass 1 counted (body_min 0.25); passes 2-5 found no change, so v1 = v2 = v3 = v4 = v5.
No frozen version contains a change flagged "seen on validation by W1" (the ES half-size candidates never became a
version: S2 pass 4 picked it and its check failed; in S1 it was never the pick).
Costs 1x: NQ 0.3625 pt, ES 0.295 pt a fill; 2x doubles them. `evalv.py valid` refuses to run unless this block matches its
hash and `state.json`, and refuses a second run (marker `out/VALID_READ_DONE`).

sha256 of the JSON block: `15feb3bde34739cd465f7a3c7982b6c630513bcef4b15fd07136cb0035ff7368`

```json
{
 "S1": {
  "v0": {},
  "v1": {},
  "v2": {},
  "v3": {},
  "v4": {},
  "v5": {}
 },
 "S2": {
  "v0": {},
  "v1": {
   "body_min": 0.25
  },
  "v2": {
   "body_min": 0.25
  },
  "v3": {
   "body_min": 0.25
  },
  "v4": {
   "body_min": 0.25
  },
  "v5": {
   "body_min": 0.25
  }
 }
}
```
