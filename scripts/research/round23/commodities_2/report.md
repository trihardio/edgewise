# Commodities where China moves first (lab commodities_2, round 23, 25 December 2026)

## Verdict
**Does anything here add to the whole account? No, not proven.** With money of its own every version takes growth away from the six books (-0.3 to -1.6 points a year at the same bad-case fall).
Held as futures on top of money that is already at work, the Commodity Mix *plans* +0.6 to +0.9 points, but over 2022-26 it added nothing (-1.1 and -0.3 points at equal swings, t -0.8 and -0.3).
- **China leads the West is dead.** The 0.72 came from a slip in counting holidays. Counted right it is 0.32 since 2018 and -0.12 in 2006-17, years nobody had tested.
- **Trend-carry since April 2024 is 0.22 to 0.36, not "about zero" (-0.02).** One standard error is 0.60, so it is neither dead nor proven. It adds nothing to the six (-0.2).
- **One thing is worth a small paper account (MOONSHOT): the Commodity Mix in the 11 goods that have a small contract.** Whole contracts, $40,000 book: 5.5% a year over cash since 2005, Sharpe 0.68 (expect 0.60), fall 21.5%. In funds the mix made 0.44.

## 1. China leads the West
New data: Sina's main-contract series from 2005 (`f_cn0.py`). It jumps when the contract changes; on such days only the session's own move counts. Against real single contracts, 2019-26, the 63-day sums correlate 0.97 to 1.00 (`t_roll.py`).

| Sharpe after costs | 2006-17 (fresh) | 2018 to Mar 2024 | since Apr 2024 | since 2018 |
|---|---|---|---|---|
| Round 22's number | - | 0.58 | 1.01 | 0.72 |
| Same rule, West's moves on Chinese holidays counted | - | 0.27 | 0.44 | 0.32 |
| Same rule with the slip, main contract | -0.08 | 0.43 | 1.01 | 0.61 |
| 11 goods counted right, yuan taken off | -0.11 | 0.46 | 0.69 | 0.53 |
| the same, tax and tariff days taken off too | -0.10 | 0.41 | 0.47 | 0.43 |
| 5 metals never tested (aluminium, zinc, nickel, lead, tin) | 0.00 | -0.49 | 0.49 | -0.21 |
| 16 goods, seven look-backs averaged, yuan and tax off | -0.02 | 0.44 | 0.45 | 0.44 |

- **The slip:** China is shut about 18 weekdays a year on which the West trades. Round 22 left the West's moves on those days out, but kept China's catch-up day. So the score partly measured what the West did in Chinese holidays. That alone is no edge: 0.12 in 2006-17, 0.12 since 2018 on 14 other goods.
- **Start days** (yuan off, 11 goods, since 2018): set weekly 0.45 on average, monthly 0.32 (worst -0.06), quarterly 0.10 (worst -0.26). In 2006-17 every one is about -0.1 to -0.2.
- **Luck:** scores dealt to the wrong goods do as well in 0.3% of 300 tries since 2018 and 1.7% since 2006; signals years late in 5.7% and 13%. There is a trace of information, but since 2006 it pays 0.15, and nothing (0.04) at double costs.
- Tax and tariff dates are from memory (Chinese sales tax 2017-19, soy tariffs 2018-19 and 2025, American copper tariff 2025).

**Goods priced first in China against Western shares** (iron ore, steel, coal, aluminium, methanol and others on 30 American-listed shares, market hedged). China's move over 21, 63 and 126 days: 0.52 since 2005, 2x costs 0.44. The share's own trend makes 0.26, Western goods as the signal 0.24; beside both, China keeps 6.5% a year (t 2.3).
Not claimed: Alcoa, Century and Teck give 7.2 of its 11.3 points (0.22 without them), the fall was 55%, goods dealt to wrong shares do as well in 7%, and it adds -0.7 to the six. The list holds today's names only.

## 2. Commodity Mix and China Ranks together, beside the six books
Round 22's portfolio simulator and rules. "Added" is planned growth a year at the same bad-case fall, crypto at 1x / 2x. Under 0.5 is noise.

| | Own money | On top as futures (0.4 of the account) | Tested gain on top, 2022-26, equal swings |
|---|---|---|---|
| Both, each at 1x, fractions | -0.4 / -0.4 | +1.0 / +1.2 | +0.2 / +1.2, t 0.1 / 0.7 |
| Commodity Mix alone, fractions | -0.8 / -0.7 | +0.6 / +0.7 | +0.4 / +1.0, t 0.2 / 0.7 |
| Mix in 17 funds | -1.6 / -1.6 | -1.2 / -1.1 | 0.0 / +0.7 |
| Mix, all 26 goods, whole contracts, $100,000 book | - | +0.3 / +0.3 | 0.0 / +0.2 |
| **Mix, 11 goods with small contracts, $40,000 book** | -0.8 / -0.5 | **+0.6 / +0.9** | **-1.1 / -0.3, t -0.8 / -0.3** |
| Mix in small contracts and the 14 Chinese goods open to foreigners | -0.5 / -0.3 | +0.6 / +1.2 | -3.0 / -1.6, t -1.4 / -0.7 |
| Trend-carry on fund prices (0.2 of the account at 10% risk) | - | -0.2 / -0.2 | -0.9 / -0.4 |
| The mix's swings without any edge | - | -0.4 / -0.1 | -3.2 / -2.5 |

- The pair moves with none of the six (weekly at most 0.1). It fails because each dollar for it leaves a book that plans more.
- **The Chinese half cannot be bought as tested.** With only the 14 goods I could confirm as open to foreigners: 0.48 instead of 0.80, fall 13.7%, red in five of eight years. Random sets of 14 make 0.53 on average.
- On top means futures margin (about 15% of the size, charged at 2% a year) beside the shares. It needs a futures account. In funds it would need a margin loan.

## 3. The survivor: Commodity Mix in small contracts (MOONSHOT)
Round 22's reviewed no-curve mix, held only in WTI, heating oil, gasoline, gas, gold, copper, corn, wheat, soybeans, meal and soybean oil, resized to 10% risk and at most 1x.

| $40,000 book, whole contracts, over cash | A year | Sharpe | Fall |
|---|---|---|---|
| 2005-26 | 5.5% | 0.68 | 21.5% |
| 2x costs | 5.0% | 0.62 | 22.6% |
| 2010 on / 2018 on / 2022 on | 4.2 / 4.1 / 3.3% | 0.55 / 0.53 / 0.43 | 21.5 / 16.9 / 13.4% |
| without its best year (2020) | | 0.55 | |

By year, %: 05 -2, 06 13, 07 18, 08 3, 09 20, 10 23, 11 -4, 12 -1, 13 8, 14 8, 15 3, 16 6, 17 -4, 18 -14, 19 1, 20 33, 21 6, 22 -3, 23 7, 24 12, 25 4, 26 -2.
- **Expect 0.60, not 0.68:** 28 runs with books of $30,000 to $60,000 and four trading bands gave 0.45 to 0.69.
- 231 trades (a good held on one side) since 2005, 47.6% won, +0.65 of a normal month's swing each. About 47 contracts a year, 0.22% a year in fees. Filled 1, 5, 20 days later: 0.67, 0.60, 0.50. Costs times five: 0.44.
- Luck: dealt to the wrong goods as good in 1.0% of 200 tries, signals years late in 7.5%, holding all 11 makes 0.33.
- **Same bet** as round 22's Commodity Mix (0.78 a week). This is its holdable form, not a new idea.

**What could break it:** corn, soybean oil and soybeans earn 3.6 of the points (0.44 without them, before costs); 2017-19 fell 21.5%; 26 markets chose the rules that 11 now follow; contract sizes in dollars are today's for all years, and the small grain contracts exist only since February 2025; spreads are my assumptions, the small oil-product contracts trade thinly.

**Keep** on 31 December 2027 if it is above cash after costs and moves at least 0.6 a week with the mix in fractions. **Drop** at once at a fall of 20%, or on 31 December 2027 if it is more than 5% below cash or that link is under 0.6. One year cannot prove a Sharpe of 0.6: the test checks fills and rounding, not the edge.

## 4. Trend-carry since April 2024 on fund prices (`tc.py`)
| Sharpe / a year at 10% risk | 2000 to Mar 2024 | since Apr 2024 | 2x costs | 2024, 25, 26 (%) |
|---|---|---|---|---|
| As round 19 left it | 1.22 | -0.02 / -0.7% | -0.14 | 3.5, 6.1, 2.5 |
| Fund prices, round 19's carry | 1.22 | 0.22 / 1.7% | 0.08 | 4.8, 14.7, 0.2 |
| Fund prices, no carry for commodities | 1.22 | 0.36 / 3.1% | 0.21 | 4.1, 12.9, 6.5 |

The faulty prices cost 2.4 to 3.8 points a year, most of it in grains and metals. Round 19's index and bond prices are right (weekly 0.98 to 1.00 with SPY, QQQ, IWM, IEF, TLT). The book needs dozens of futures at about 6.5 times the account: not for a small one.

## Live feed
Yahoo: every listed contract and the funds. CFTC reports on Fridays, USDA on Mondays and Thursdays, the gas and weather feeds of the gas book. No key.

## Files
`all.sh` runs everything. Returns: `returns_mix_small_contracts.csv` (survivor, over cash, 2005 to 21 December 2026), `returns_china_goods_western_shares.csv` (not claimed). `trials.csv`: 120 versions; about 40 portfolio runs are in `pair.log`, `pair2.log`, `pair4.log`.
Not checked: a rebuild by someone else; real spreads of the small contracts; which Zhengzhou goods opened in January 2026.
