---
type: concept
status: draft
family: Quant
aliases: ['Fundamental law', 'Grinold law', 'IR = IC x sqrt(breadth)', 'Information coefficient', 'Transfer coefficient']
detector: not built (reference; a score-vs-outcome IC could be computed from the confluence score)
tags: [concept, quant, portfolio, skill, sizing]
source: claude
updated: 2026-11-27
---
# Fundamental Law of Active Management

## Definition
How good can an active strategy be, given its skill and how often it can use it? Grinold (1989):

$$\text{IR} \approx \text{IC}\times\sqrt{\text{BR}}$$

- **IR**, the information ratio: excess return over a benchmark divided by the tracking error (risk of that excess return).
- **IC**, the information coefficient: the correlation between the forecast and the realised return. A good IC is small:
  0.02 to 0.10.
- **BR**, breadth: the number of **independent** bets per year.

Clarke, de Silva and Thorley (2002) add the **transfer coefficient** TC, the correlation between the ideal weights and the weights
you actually hold after constraints (no shorting, position caps, costs):

$$\text{IR} \approx \text{TC}\times\text{IC}\times\sqrt{\text{BR}}$$

## Why it should work
It is a result of portfolio maths, not a market effect. If each bet has a small edge and the bets are independent, edges add
and noise adds more slowly: risk grows with $\sqrt{N}$, expected gain with $N$. So doubling skill (IC) is worth the same as
quadrupling the number of independent bets.

| IC | Independent bets / year | IR |
|---|---|---|
| 0.05 | 100 | 0.50 |
| 0.10 | 25 | 0.50 |
| 0.02 | 400 | 0.40 |

(arithmetic from the formula, not data)

## Evidence in the literature
- Grinold (1989), "The Fundamental Law of Active Management", *Journal of Portfolio Management*. The 1989 origin is confirmed by
  later papers; I did not retrieve the article, so volume and pages are unverified. Developed by Grinold and Kahn (1994, book).
- Clarke, de Silva and Thorley (2002), *Financial Analysts Journal* 58(5), 48-66. Constraints such as no short sales and position limits
  reduce the transfer of information into positions. Real performance is only a **fraction (0.3 to 0.8)** of what the original law
  predicts. TC is 1.0 only with no constraints.
- The law needs **independent** bets. Correlated bets (3 IDX banks, a sector move) count as less than one bet each; breadth is
  the effective number, not the trade count. In `config/risk.yaml`, `max_positions_same_cluster: 3` exists for a reason.
- IC from a backtest is noisy. With N observations the standard error of a correlation is roughly $1/\sqrt{N}$, so IC = 0.05 needs
  hundreds or thousands of observations to be told from zero. Related: [[Probability and Statistics for Trading]].

## Emerging markets / Indonesia evidence
None found for the law itself. It is a framework, not an effect. IDX is a concentrated market with high correlation in
sell-offs, so effective breadth is lower than the list of 800+ stocks suggests.

## How it backs a confluence in Edgewise
What the law says about **few strong trades vs many weak ones**:
- Skill matters more per unit than count: 4x the trades only equals 2x the skill. A rule that drops half the trades but doubles the IC
  (the confluence score filter) is worth about 1.4x in IR; a rule that doubles the trades at the same IC is worth about 1.4x too.
  So neither is free. The question is the IC of the marginal trade.
- Breadth is capped for a small account: `max_open_risk_pct: 5.0` and `max_positions_same_cluster: 3` limit how many bets can be
  open, and TC is below 1 because IDX is long-only and capped by lots. That makes IC (selectivity) the lever Edgewise can pull.
- The **return** priority (memory: "return comes first, fewer trades with similar gain is fine; 1-2 confluence trades are too weak") fits:
  confluence is useful only if the score has a positive IC with outcome. Test it. Hypothesis: the Spearman correlation between
  `confluence score` at entry and realised R is positive and above 0.05 out of sample. Not measured.
- A strategy with 80 trades that clears the gate by luck has a noisy IC. The `min_trades: 100` gate is a breadth/precision check as
  much as a significance check.

## In Edgewise
- Function: not built. A small script could compute the IC of the confluence score against R from `vault/40-Backtests/` trade files.
- Who reads it: strategy-lab designer and edge-critic (is the claimed edge a high-IC or a high-count story; is breadth really independent),
  backtest validator (IC of the score, effective number of bets), trade-planner (why a 6/10 score minimum), screener (how many names are worth
  scanning). Research technicals: not needed.

## Sources
- Clarke, de Silva, Thorley 2002: https://ideas.repec.org/a/taf/ufajxx/v58y2002i5p48-66.html (checked 2026-11-27)
- Clarke, de Silva, Thorley 2005 (follow-up): https://ideas.repec.org/a/taf/ufajxx/v61y2005i5p70-83.html (named in results; not read)
- CFA Institute technical appendix (IR = TC x IC x BR): https://www.cfainstitute.org/-/media/documents/support/programs/cfa/technical-append-to-analysis-of-active-portfolio-mgmt.pdf (checked 2026-11-27)
- Grinold 1989: secondary descriptions only, e.g. https://arxiv.org/pdf/physics/0601166v2 (checked 2026-11-27)
- `config/risk.yaml` (read 2026-11-27)
