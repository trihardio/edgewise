# Stage 2 (written 2026-12-11 from DESIGN results only; no validation number had been computed)

Design read (engine M, 2021-04 .. 2022-12, BTC + ETH, `out/versions_design.csv`, `out/controls_design.csv`):
- Best filter: **F2** (DVOL at or above its trailing 365-day median). V21 (IC 7d) mean R +0.131, V22 (IC 28d) +0.117,
  both 47 trades on 34 entry days; every other filter at or below +0.035.
- Best management: **SL2x** (V12 +0.022 vs hold V03 +0.011 at 7d; V15 -0.001 vs V06 -0.016 at 28d). TP50 hurt both.
- Best structure: **IC 0.30/0.10** (V08 +0.047), then IC 0.20/0.05. Best tenor: **7d**.

Stage-2 versions (4 of the 6 allowed; total 38 versions):
| # | Structure | Short/wing | Tenor | Filter | Management |
|---|---|---|---|---|---|
| V35 | IC | 0.20/0.05 | 7d | F2 | SL2x |
| V36 | IC | 0.30/0.10 | 7d | F2 | hold |
| V37 | IC | 0.30/0.10 | 7d | F2 | SL2x |
| V38 | IC | 0.20/0.05 | 28d | F2 | SL2x |

Design-pass versions before stage 2: V21 and V22 only. Finalists (at most 3) will be the design-passing versions with
the highest design mean R, read from the stage-2 design table, written to `finalists.md` before validation is scored.
