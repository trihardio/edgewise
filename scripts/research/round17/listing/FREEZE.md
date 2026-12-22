# FREEZE: Crypto Listing Decay Short (X2), final read
Written 2026-12-21T21:56:47.825404+00:00, before any entry on or after 2024-07-01 was computed for v1..v5.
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
{
 "versions": {
  "v0": {
   "name": "X2-v0"
  },
  "v1": {
   "name": "X2-p1d",
   "size": "tilt_S"
  },
  "v2": {
   "name": "X2-p1d",
   "size": "tilt_S"
  },
  "v3": {
   "name": "X2-p1d",
   "size": "tilt_S"
  },
  "v4": {
   "name": "X2-p4f",
   "size": "tilt_S",
   "p": {
    "be_r": 1.5
   }
  },
  "v5": {
   "name": "X2-p5d",
   "size": "tilt_S",
   "p": {
    "be_r": 1.5,
    "part_r": 1.25
   }
  }
 },
 "full_parameters": {
  "v0": {
   "name": "X2-v0",
   "amin": 10,
   "amax": 24,
   "down": true,
   "stop_n": 5,
   "stop_min": 0.05,
   "target_r": 2.0,
   "part_r": 1.0,
   "part_pct": 0.5,
   "be_r": 1.0,
   "tstop": 60,
   "stop_max": 0.0,
   "skip_wide": 0.0,
   "size": null
  },
  "v1": {
   "name": "X2-p1d",
   "amin": 10,
   "amax": 24,
   "down": true,
   "stop_n": 5,
   "stop_min": 0.05,
   "target_r": 2.0,
   "part_r": 1.0,
   "part_pct": 0.5,
   "be_r": 1.0,
   "tstop": 60,
   "stop_max": 0.0,
   "skip_wide": 0.0,
   "size": "tilt_S"
  },
  "v2": {
   "name": "X2-p1d",
   "amin": 10,
   "amax": 24,
   "down": true,
   "stop_n": 5,
   "stop_min": 0.05,
   "target_r": 2.0,
   "part_r": 1.0,
   "part_pct": 0.5,
   "be_r": 1.0,
   "tstop": 60,
   "stop_max": 0.0,
   "skip_wide": 0.0,
   "size": "tilt_S"
  },
  "v3": {
   "name": "X2-p1d",
   "amin": 10,
   "amax": 24,
   "down": true,
   "stop_n": 5,
   "stop_min": 0.05,
   "target_r": 2.0,
   "part_r": 1.0,
   "part_pct": 0.5,
   "be_r": 1.0,
   "tstop": 60,
   "stop_max": 0.0,
   "skip_wide": 0.0,
   "size": "tilt_S"
  },
  "v4": {
   "name": "X2-p4f",
   "amin": 10,
   "amax": 24,
   "down": true,
   "stop_n": 5,
   "stop_min": 0.05,
   "target_r": 2.0,
   "part_r": 1.0,
   "part_pct": 0.5,
   "be_r": 1.5,
   "tstop": 60,
   "stop_max": 0.0,
   "skip_wide": 0.0,
   "size": "tilt_S"
  },
  "v5": {
   "name": "X2-p5d",
   "amin": 10,
   "amax": 24,
   "down": true,
   "stop_n": 5,
   "stop_min": 0.05,
   "target_r": 2.0,
   "part_r": 1.25,
   "part_pct": 0.5,
   "be_r": 1.5,
   "tstop": 60,
   "stop_max": 0.0,
   "skip_wide": 0.0,
   "size": "tilt_S"
  }
 },
 "sha256": {
  "core.py": "eba67e2e3763fd0e449022e29bec0e09d66054542287de4a6baf382ab13c05e7",
  "lib.py": "04038d0c2cb84410fd4a23ce82651e02532fdad0db4cd5dd23f3c421ea840899",
  "x2.py": "04330c2ea896291cb823db06ad20bf1d5b2071069581b9b98f4d4b02199fa641",
  "x1.py": "3827952da6be20f9834e5b1414a5e460f31d4c6b7e78173bccbb9b24be520d9e",
  "listing.py": "f937fc745e4b29d00c403515c7dee9555e6ed493da419d8e4cb0ffa97774c170",
  "gates.py": "9d4a26d0f0a38fcf493b9016d6865fb46f5954df525318f478471d635318852c",
  "params.py": "ee44db1772c1b3ea251149b7405809be691d17711349dae03f15bee729dae431",
  "passrun.py": "ac8f9835b2b67e6e803d2b5bc21537ebe60996a4724f4a6d3333017e107894aa",
  "validate.py": "0eaf23c3928143573c0f038250647ddb49d8f1e24d9396f2ee94d5cf8f79cfc4",
  "final.py": "6faffad8bd1c3dbd6bbd4346aaefccf2d6fa77c2c40779a812da5910158c42fa",
  "check.py": "1f36119289c19dad8e63b792b09c7590c41c271a0391aa2339f204c9da3bf5b4",
  "../../round16/p2_data/universe.csv": "625c5d84aec7028ba6dd048d364e2b5f5dacd8395396c5daab7902522bf8d647",
  "../../round16/p2_data/pit_rank.parquet": "a050c23a03aba3907210687ab89409c617cc266bcd110ee20c3a683b4b117f9d"
 },
 "round16_original_sha256": {
  "core.py": "935806f582928ebd349384dab29e775da6ec393948443574f8554e66660af8d5",
  "lib.py": "04038d0c2cb84410fd4a23ce82651e02532fdad0db4cd5dd23f3c421ea840899",
  "x2.py": "4f9efdd686bf2a299886739be13a36717922cab2cfbe0ba67ed9054cf81e09b7",
  "x1.py": "3827952da6be20f9834e5b1414a5e460f31d4c6b7e78173bccbb9b24be520d9e",
  "listing.py": "f937fc745e4b29d00c403515c7dee9555e6ed493da419d8e4cb0ffa97774c170",
  "gates.py": "9d4a26d0f0a38fcf493b9016d6865fb46f5954df525318f478471d635318852c",
  "params.py": "ee44db1772c1b3ea251149b7405809be691d17711349dae03f15bee729dae431",
  "passrun.py": "ac8f9835b2b67e6e803d2b5bc21537ebe60996a4724f4a6d3333017e107894aa",
  "validate.py": "63d173a71783720630a0a26663531b338161e99616e7e1cf235716ed0e56926c",
  "../../round16/p2_data/universe.csv": "625c5d84aec7028ba6dd048d364e2b5f5dacd8395396c5daab7902522bf8d647",
  "../../round16/p2_data/pit_rank.parquet": "a050c23a03aba3907210687ab89409c617cc266bcd110ee20c3a683b4b117f9d"
 }
}
```
sha256 of the JSON block: `0a5cc3de72840c88745149b842399bcb2bec07311ccd2a04d89d861a2ac699dd`
