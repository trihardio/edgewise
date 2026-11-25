What was tested before the rules were frozen, all on the in-sample period (June 2022 to May 2025) unless a line
says otherwise. Scripts: `scripts/research/idx_brief/` (r1 to r10). Costs: buy 0.15%, sell 0.25%, one tick of
slippage each way unless stated. "Liquid" = median value traded ≥ Rp10B a day, price ≥ Rp100.

**1. Where the day's return comes from (r1, r2, r4, r6).** For liquid stocks the open-to-close move averages −0.19%
(Yahoo list) or −0.10% (exchange data, delisted names included), while the overnight gap averages +0.14%. On hourly
bars the day's high falls in the first hour on 64% of stock-days and the low on 54%. Buying the open buys the top of
the day on average. One IDX tick is 0.44% of the price at the median, so a round trip with fees and one tick each way
costs about 1.3%.

**2. Ranking by one feature or a mix, buy next open, sell next close (r1, r2).** Rank correlations with the next
open-to-close move: yesterday's return −0.05, close location −0.04 to −0.05, ATR −0.04 to −0.06, 20-session money
flow +0.03 to +0.04, all stable by year. The best mix (weak close plus inflow) earned +0.2% gross on its top five,
−0.2% after fees alone, −1.2% with slippage. Momentum and breakout-with-volume ranks were the worst (−0.4% to −0.6% gross).

**3. Dip-buying with limit orders (r3).** A limit 0.5, 1 or 1.5 ATR under the close, sold at the close or the next
open: −0.3% to −0.6% per fill after fees. The fills are the days that keep falling.

**4. Gap-down bounce (r3, r4, r5).** A stock opening 3% or more below the prior close looked like +1.0% net until
the exit was modelled honestly: about 1 in 4 of those days stays locked at the lower price limit, where there is no
buyer to sell to. Holding until it unlocks turns it into −0.9% on average with a worst case of −71%. Only "a 3% gap
after a normal day" stayed positive (+0.33%, 56% wins) and it faded year by year (+1.3, +0.9, +0.5, −0.9).

**5. Overnight: buy the close, sell the next open (r6).** Costs only fees (both are auctions). All liquid: −0.26%.
Strong closers that could actually be bought: +0.1% to +0.3%, wins 46% to 53%. Stocks closing at the upper limit
gap up +3.5% the next morning 79% of the time, but nobody sells at the limit, so they cannot be bought.

**6. Swing, 5 to 40 sessions (r3, r5, r7).** In the liquid universe and in the 50 or 100 largest stocks: breakouts
with volume, pullbacks in an uptrend, deep pullbacks, 60- and 120-session momentum, low volatility, price above
average cost, inflow, trend filters and an index filter (IHSG above MA20). Nothing had a stable positive return
after fees; win rates sat between 39% and 48%. The universe itself fell: an equal-weight basket of liquid stocks
lost 31% in-sample while the IHSG was flat (+0.4%).

**7. Foreign flow, trade size and foreign share from the exchange's summaries (r9).** Foreign net buying over 5 or
20 sessions did not predict the next 1 to 10 sessions (rank correlation −0.02 to +0.01; heavy net buying −0.61% at
5 sessions against −0.74% for all). The share of trading done by foreigners did separate stocks: the lowest tenth
lost 2.3% over 10 sessions against 0.5% for the highest, a reason to avoid retail-only names, not a way to make
money. For the index, a day of foreign net buying above 3% of value was followed by an up day 55.8% of the time,
net selling 50.9%.

**8. IHSG next-day direction (r5).** A walk-forward logistic model on the day's own move, breadth, Asia's close and
the previous US session scored 48.4% at the close, below always saying "up" (53.8%). With the overnight US close
added it scored 55.4% (58.1% on its confident days). The plain rule "follow the sign of the S&P 500's night"
scored 57.5% in-sample and 60.9% out of sample.

**9. Ten ranking families through the brief's own simulator (the table above).** All negative in-sample: intraday
−0.47R to −0.65R, swing −0.28R to −0.38R per trade. The frozen rules are the deck's own logic for swing
(`priority_flow`) and weak closers with inflow for intraday (`weak_close_flow`); `deep_pullback` was 0.1R less bad
for swing but picks stocks the risk map marks defensive, and the difference does not change the verdict.

**10. Switching the picks off after a bad US night (r10).** Tested after freezing, both periods shown: the picks
lose in every S&P 500 bucket (intraday −0.29R to −0.51R, swing −0.20R to −0.48R), because the open already carries
the night's move. No gate was added.

**What did hold up.** The next-session range for the IHSG: built to hold 80% of sessions, it held 78.8% in-sample
and 82.4% out of sample. The US-night table for the index. The avoid signals: high ATR, far above MA20, low foreign
share.

**Not tested, and why.** Anything needing the order book, the running trade or broker codes (paid data). Intraday
entries after the first hour with hourly stops (hourly bars cover two years and the first-hour effect, −0.14%, is a
tenth of the cost). Short selling (not available to a retail cash account). Buying strong stocks during the session
before they lock at the upper limit: it needs live intraday data and is the classic pump chase.
