# Round 16 W3 (IDX): changes for the lead

Each change lists its measured effect and whether the evidence is in-sample. Nothing here was tuned: Part A's rule
was fixed in `PREREG.md` before any result.

## 1. Switch the IDX near-miss route off (stops the bleed)
`config/screener.yaml`, `forward_bot.idx` (line 121):
```yaml
    near_miss: false              # round 16 W3: near-misses lose in every class, regime and band on 2002-26 history
```
Or delete the line; the bot then defaults to off.
- **Effect (demo Rp 100 m; fired at 1%, near-misses at 0.3%; median of 20 same-day orders):**

  | window | fired + near-misses (today), 1x / 2x | fired only, 1x / 2x |
  |---|---|---|
  | daily validation 2018-26 | -75.6% / -97.8% | +8.3% / -39.1% |
  | daily design 2002-17 | -99.9% | +365.3% (1x) |
  | hourly 2024-26 | -83.9% | -17.5% |
  | hourly 2020-23 | -58.1% | -44.5% |

- **Per trade:**
  - All near-misses, live path, validation: daily -0.08R to -0.10R at 1x, -0.31R at 2x; hourly -0.49R at 1x,
    -1.67R at 2x.
  - 2026 bear episode: hourly near-misses -0.42R at 1x and -0.96R at 2x. The live paper book's 17 intraday closes
    made -0.96R each.
- **Not in-sample:** this is a replay of the live path; nothing was chosen from it.
- **Why round 15's one-clause fix (A1, skip rows missing `regime(`) is not enough:** 90%+ of the near-misses the route
  buys are missing the trigger itself (class NT), with no gate missing. NT makes -0.41R (design) and -0.09R
  (validation) at 1x, and -1.07R / -0.33R at 2x. A1's clause would keep all of them.
- Open paper positions: 23, all near-misses. Leave them to their own exits; they stay judged apart (D-193).

## 2. Keep stocks under Rp 1 bn a day out of the bot (the Screener can still show them)
- **Where:** `forwardtest/bot.py` `why_not()`. Add a check against the scan's traded value, `u["value"]` (median of
  20 sessions). Carry it into the row if the row lacks it.
- **Config:** a new key, `forward_bot.idx.min_value: 1000000000`.
  ```python
  if cfg.get("min_value") and (row.get("value") or 0) < cfg["min_value"]:
      return "trades under Rp 1 bn a day"
  ```
- **Effect, live path validation, under Rp 1 bn:**

  | | daily, 1x / 2x | hourly, 1x / 2x |
  |---|---|---|
  | fired | +0.014R / -0.331R (436 trades) | -0.280R / -1.701R |
  | near-misses | -0.066R / -0.364R | -0.753R / -2.275R |

  Both fail the preregistered rule: both must stay above 0R at 2x in both windows.
- **Stronger measured option, Rp 5 bn (the tested book's floor, round 15 I52):** fired setups at Rp 5 bn+ give
  daily validation +50.3% / +13.2% at 1x / 2x and hourly 2024-26 +14.9%. Fired at every size give +8.3% / -39.1%.
  D-196 declined this floor because it undoes D-193's every-stock universe. That is Rassam's call; these are the
  numbers.

## 3. Screener and Brief: unfired rows are "setting up", never picks
The Brief picks are the scan's rows, near-misses included (D-113, D-193). Show only fired rows as picks. List the rest
under a "setting up, not a trade" heading, with the missing conditions. The "calls are terrible" complaint is these
rows.

## 4. Not changed (measured, no case)
- **Part B, faster turn labels (follow-through, breadth thrust, washout reclaim):** none beats G2 on design. In the
  2026 bear all three lose: -0.31R, -0.73R and -0.15R. Keep D-190's `regime("idx") > 0`.
- **Part C:** no new rule passes. C2-5 (Minervini template + VCP buy stop, SMA50 trail) is the nearest. It makes
  +0.447R in validation, but fails on its best stocks and days and on year consistency. Official grade C. No YAML and
  no paper route.
- **Part D:** no 1-30 minute IDX rule. The round trip is 1.3-3.2x the median 15-60 minute range.
- **Hourly v3 rules:** their fired entries lose in both hourly windows (-0.19R and -0.16R at 1x, -0.48R and -1.12R at
  2x). D-187 keeps them scanning by Rassam's choice. With item 1 done, the bot buys only their fired setups. If he
  wants the hourly bleed gone too, set the 8 YAMLs to `rejected`.

## 5. Research harness note
`scripts/research/round14/w1_idx_bear/common.py prime_regime` writes labels into `regime._MEMO`. Since that file
changed, `_MEMO` holds closes, so the old pin gives wrong labels. Use round 15 W5's `pin_idx_regime` (or this
folder's `w3common.prime`).
