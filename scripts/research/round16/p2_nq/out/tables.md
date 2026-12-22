| version / split | trades / days / a year | win / BE win | mean R 1x / 2x / gross | PF 1x / 2x | control random / shift | w/o best inst / best 10 days | boot mean R 5/50/95 | MC dd95 0.25% / 1% | demo 0.25% 1x %/yr / dd | 0.25% 2x | 1% 1x | 1% 2x |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S1_v0 design | 2472 / 961 / 412.0 | 0.364 / 0.317 | +0.1066 / +0.0498 / +0.1634 | 1.234 / 1.101 | -0.0282 / +0.0077 | +0.1049 / +0.0295 | +0.036 / +0.105 / +0.181 | 22.5 / 66.1 | +10.81 / 9.5 | -2.74 / 15.3 H | -1.99 / 15.4 H | -2.67 / 15.0 H |
| S1_v0 VALID | 1639 / 635 / 415.7 | 0.397 / 0.360 | +0.0753 / +0.0475 / +0.1031 | 1.172 / 1.104 | -0.0170 / -0.0319 | +0.0478 / -0.0324 | -0.008 / +0.074 / +0.161 | 23.2 / 67.1 | +7.38 / 12.1 | +4.32 / 14.6 | -3.14 / 16.5 H | -3.65 / 17.8 H |
| S2_v0 design | 1698 / 1197 / 283.0 | 0.250 / 0.227 | +0.1044 / +0.0596 / +0.1491 | 1.135 / 1.074 | -0.0022 / +0.0012 | -0.0104 / +0.0029 | -0.005 / +0.103 / +0.218 | 30.8 / 79.6 | +6.94 / 14.3 | +0.72 / 15.1 H | -2.78 / 15.6 H | -2.84 / 15.9 H |
| S2_v0 VALID | 1492 / 904 / 378.4 | 0.233 / 0.231 | +0.0071 / -0.0291 / +0.0434 | 1.009 / 0.964 | +0.0117 / -0.0605 | -0.0558 / -0.1058 | -0.107 / +0.004 / +0.123 | 42.8 / 91.0 | -1.42 / 15.1 H | -3.38 / 15.4 H | -4.40 / 16.2 H | -4.54 / 16.8 H |
| S2_v1 design | 1395 / 1016 / 232.5 | 0.277 / 0.233 | +0.1944 / +0.1511 / +0.2377 | 1.262 / 1.195 | +0.0086 / -0.0045 | +0.0559 / +0.0751 | +0.074 / +0.193 / +0.319 | 21.0 / 63.0 | +11.33 / 10.2 | +8.56 / 10.7 | -2.69 / 15.1 H | -2.68 / 15.1 H |
| S2_v1 VALID | 1215 / 781 / 308.2 | 0.254 / 0.242 | +0.0527 / +0.0172 / +0.0882 | 1.069 / 1.022 | +0.0070 / -0.0440 | -0.0523 / -0.0798 | -0.070 / +0.051 / +0.184 | 32.9 / 81.8 | +3.41 / 14.6 | -1.48 / 15.0 H | -4.15 / 15.4 H | -4.30 / 15.9 H |

(H = halted by the 15% drawdown rule; return a year from the demo end equity, design 6.0 years, validation 2023-01-01..last bar)

- S1_v0 design years (n, 1x, 2x): 2017 416 -0.047 -0.167; 2018 396 +0.366 +0.299; 2019 420 -0.041 -0.103; 2020 387 +0.167 +0.132; 2021 397 +0.109 +0.072; 2022 456 +0.104 +0.082
  regimes (n, 1x | 2x): bear 397 +0.099 | +0.075; bull 1220 +0.086 | +0.026; mixed 528 +0.227 | +0.188; none 327 -0.000 | -0.117
  by instrument: ES 1227 +0.1049 PF 1.206; NQ 1245 +0.1083 PF 1.269
- S1_v0 VALID years (n, 1x, 2x): 2023 409 +0.028 -0.008; 2024 418 +0.203 +0.168; 2025 382 +0.009 -0.013; 2026 430 +0.056 +0.036
  regimes (n, 1x | 2x): bear 111 +0.189 | +0.175; bull 1144 +0.074 | +0.043; mixed 384 +0.046 | +0.023
  by instrument: ES 842 +0.0478 PF 1.100; NQ 797 +0.1044 PF 1.262
- S2_v0 design years (n, 1x, 2x): 2017 104 -0.128 -0.199; 2018 254 +0.206 +0.155; 2019 234 +0.122 +0.065; 2020 351 +0.041 +0.001; 2021 339 +0.155 +0.115; 2022 416 +0.102 +0.068
  regimes (n, 1x | 2x): bear 364 +0.142 | +0.108; bull 808 +0.135 | +0.088; mixed 449 +0.097 | +0.053; none 77 -0.353 | -0.427
  by instrument: ES 504 -0.0104 PF 0.987; NQ 1194 +0.1528 PF 1.199
- S2_v0 VALID years (n, 1x, 2x): 2023 342 -0.007 -0.050; 2024 349 +0.028 -0.010; 2025 396 +0.042 +0.006; 2026 405 -0.033 -0.062
  regimes (n, 1x | 2x): bear 123 -0.218 | -0.245; bull 1013 +0.029 | -0.008; mixed 356 +0.022 | -0.014
  by instrument: ES 588 -0.0558 PF 0.933; NQ 904 +0.0481 PF 1.063
- S2_v1 design years (n, 1x, 2x): 2017 91 -0.036 -0.106; 2018 205 +0.377 +0.327; 2019 191 +0.194 +0.139; 2020 291 +0.132 +0.094; 2021 279 +0.205 +0.164; 2022 338 +0.191 +0.159
  regimes (n, 1x | 2x): bear 288 +0.278 | +0.247; bull 674 +0.222 | +0.175; mixed 366 +0.158 | +0.116; none 67 -0.245 | -0.317
  by instrument: ES 446 +0.0559 PF 1.073; NQ 949 +0.2595 PF 1.356
- S2_v1 VALID years (n, 1x, 2x): 2023 282 +0.072 +0.029; 2024 289 +0.043 +0.006; 2025 320 +0.061 +0.025; 2026 324 +0.036 +0.009
  regimes (n, 1x | 2x): bear 91 -0.172 | -0.196; bull 841 +0.071 | +0.034; mixed 283 +0.071 | +0.037
  by instrument: ES 511 -0.0523 PF 0.936; NQ 704 +0.1289 PF 1.177

**S1_v0 paper route (12/13):** d_trades>=30 yes, d_mean>0_and_boot5>0 yes, d_pf>=1.2 yes, d_2x>0 yes, d_beats_random yes, d_beats_shift yes, v_trades>=30 yes, v_mean>0 yes, v_2x>0 yes, v_pf>=1.1 yes, v_wo_best NO, v_beats_random yes, v_3of4_years yes, paper_route_pass NO
**S1_v0 grade-B gates (validation, dd at 1% risk):** trades yes, pf NO, dd NO, exp NO, oos_is yes, pass NO, 2x>0 yes, mc_dd95<=35 NO, all NO; valid max dd at 1% 41.99%, MC dd95 67.068%

**S2_v0 paper route (6/13):** d_trades>=30 yes, d_mean>0_and_boot5>0 NO, d_pf>=1.2 NO, d_2x>0 yes, d_beats_random yes, d_beats_shift yes, v_trades>=30 yes, v_mean>0 yes, v_2x>0 NO, v_pf>=1.1 NO, v_wo_best NO, v_beats_random NO, v_3of4_years NO, paper_route_pass NO
**S2_v0 grade-B gates (validation, dd at 1% risk):** trades yes, pf NO, dd NO, exp NO, oos_is NO, pass NO, 2x>0 NO, mc_dd95<=35 NO, all NO; valid max dd at 1% 56.46%, MC dd95 90.989%

**S2_v1 paper route (11/13):** d_trades>=30 yes, d_mean>0_and_boot5>0 yes, d_pf>=1.2 yes, d_2x>0 yes, d_beats_random yes, d_beats_shift yes, v_trades>=30 yes, v_mean>0 yes, v_2x>0 yes, v_pf>=1.1 NO, v_wo_best NO, v_beats_random yes, v_3of4_years yes, paper_route_pass NO
**S2_v1 grade-B gates (validation, dd at 1% risk):** trades yes, pf NO, dd NO, exp NO, oos_is NO, pass NO, 2x>0 yes, mc_dd95<=35 NO, all NO; valid max dd at 1% 50.03%, MC dd95 81.814%
