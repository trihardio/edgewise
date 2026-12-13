# Round 2 (design only), written 2026-12-13 after the round 1 design read and before any round 2 number

Round 1 design (out/r1_design_15.csv, out/r1_design_f3.csv): all 16 versions negative; best by mean R: F1 V06 -0.044R,
V03 -0.059R, V02 -0.064R; F2 continuation V07-V09 -0.11 to -0.15R and V07 worse than both controls (real -0.154R,
random -0.105R, shifted -0.105R); F2 fade only 10 design trades; F3 V13-V16 -0.04 to -0.10R, negative in every regime,
vol, side and year cell, gross per trade about zero for momentum (-0.06%) and reversal (+0.05%) against 0.47% costs.
Positive design cells on >= 30 trades: F1 low BTC-vol state (V01 +0.040R n 1912, V02 +0.048R n 1914, V03 +0.022R
n 1908), F1 fast bear (V01 +0.057R n 839), F1 long side (V02 +0.026R n 3777). All of them negative at 2x costs.

Versions (15; total so far 31 of 40):
- V17 = V06 (F1 1h) with H = 8 hours (other time exit).
- V18 = V02 (F1 limit) on PIT ranks 41-100 only (small coins lag longest).
- V19 = V01 (F1 market) on PIT ranks 41-100 only.
- V20 = V02 gated to the low BTC-vol state (design cell +0.048R, n 1914).
- V21 = V03 gated to the low BTC-vol state (design cell +0.022R, n 1908).
- V22 = V01 gated to fast bear (design cell +0.057R, n 839).
- V23 = V02 with break-even at +1R (managed exit).
- V24 = V02 with k = 5 (threshold step).
- V25 = V02 with g >= 1.2% (DEVIATIONS D1).
- V26 = V01 with g >= 1.2% (DEVIATIONS D1).
- V27 = V02 long side only (DEVIATIONS D2).
- V28 = F2 fade (V10) with vz >= 3 (threshold step; round 1 had 10 design trades).
- V29 = F2 fade limit (V11) with vz >= 3.
- V30 = V15 (F3 reversal) with H = 12.
- V31 = V14 (F3 momentum, limit) with H = 12.
Dropped: F2 continuation (worse than both controls on design; managing exits cannot add information, List F 8).
A round 2b of at most 6 combinations may follow, chosen on round 2 design numbers and written to ROUND2b.md first.
