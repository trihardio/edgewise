---
type: concept
status: draft
family: Quant
aliases: ['Risk arbitrage', 'Tender offer arbitrage', 'Takeover arbitrage', 'Mandatory tender offer', 'MTO']
tags: [concept, quant, arbitrage, event-driven, idx, corporate-actions]
source: claude
updated: 2026-12-05
---
# Merger Arbitrage

## Definition
After a takeover or tender offer is announced, the target's price usually trades below the offer price. A **merger
arbitrage** trade buys the target and holds it until the deal closes. If the deal completes, the trader keeps the gap
(the **spread**). If it breaks, the price falls back towards where it was before the news. The payoff is many small
gains and a rare large loss. Mitchell and Pulvino (2001) found that the returns look like those of selling uncovered
index put options.

Notation, all known at the decision bar:
- K = offer price, P = last close, D = estimated price if the deal fails (the undisturbed price before the news),
  d = days to settlement.
- Gross spread s = (K − P) / P. Annualised: (1 + s)^(365/d) − 1.
- Market-implied completion probability p = (P − D) / (K − D), from P = p K + (1 − p) D. A cash offer with no other
  bidder has P below K, so p is below 1.
- Expected value of the trade at your own probability q: q K + (1 − q) D − P, before costs.

**Cash offer:** buy the target, nothing else. This is a long-only trade. **Stock-for-stock offer:** buy the target and
short the acquirer at the exchange ratio. That second leg is not available to a retail IDX account (see
[[Cointegration and Pairs]], section on the IDX short leg), so only cash offers are tradable on IDX. This is a
reasoning step, not a measured result.

## Objective detection rule
1. Event: a published offer with a cash price K and an end date. Use the timestamp of the announcement, not its date,
   so a bar that closed before the news never sees it.
2. At each close compute s, the annualised spread and p. Keep the trade only if the annualised spread after costs is
   above a hurdle you set before testing, and d is under a cap.
3. D comes from the close before the first news item (a negotiation announcement counts as news).
4. Exit when the offer settles, is withdrawn, or is raised above P by a rule fixed in advance.
5. No filter may use the final outcome (completed or broken). That is lookahead.

## Parameters
Hurdle spread, maximum days to settlement, maximum position (the loss on a break is the gap to D, not the spread),
estimate of D, how to treat an offer that is raised. On IDX the structure sets some of them (checked in the rule text,
see Sources):
- **Trigger.** OJK Regulation 9/POJK.04/2018, in force from 25 July 2018, makes a new controller of a listed company
  run a **mandatory tender offer** (MTO) for the remaining shares.
- **Period.** The offer runs 30 days, starting the day after the announcement (Art. 14a). Cash must be paid within 12
  days after the period ends (Art. 14b). So settlement is at most about six weeks after the announcement.
- **Mechanics.** A holder who sells delivers the shares to a custodian named by the new controller (Art. 15(1)) and
  may take them back at any time before the offer period ends (Art. 15(2)). Whether shares already delivered can
  still be sold on the exchange was not checked (unverified).
- **Price floor.** For a direct takeover of an exchange-listed company the offer price must be at least the higher of
  (1) the average of the daily highest trading prices over the 90 days before the announcement (the reference date
  moves to the negotiation announcement, or to the rights-issue or private-placement disclosure, where those apply)
  and (2) the price of any takeover purchase already made (Art. 17a). The other cases in Art. 17 (b onwards) were
  not read.
- Voluntary tender offers, for example before a delisting, exist under separate rules that were not read
  (unverified).

## Variants and where schools disagree
- **Cash, stock or mixed** consideration. Stock deals carry the acquirer's price risk and need the short leg.
- **Friendly or hostile.** A hostile bid is often thought to carry both a higher chance of a raised offer and a
  higher chance of failure (general market lore: unverified).
- **Insurance or liquidity premium.** Mitchell and Pulvino find that arbitrage returns move with the market only in
  severely falling markets, like short index puts, and suggest the excess return is a premium paid to arbitrageurs for
  providing liquidity. They report about 4% a year of excess return after transaction costs and nonlinear market
  exposure, on 4,750 deals from 1963 to 1998. The opposing reading, that the return only pays for bearing deal-break
  risk and holds no skill or liquidity premium, is the usual alternative (unverified).
- **Pre-announcement trading.** Buying before the news is a different strategy (insider or rumour risk). Only the
  post-announcement spread is merger arbitrage.

## Pitfalls
- **Survivorship.** A list of completed deals hides every break. Build the event list from announcements.
- **The loss is not the spread.** The gain is capped at K minus P. The loss on a break is P minus D, which is usually
  much larger (reasoning, no IDX figure measured).
- **Price limits and gaps.** IDX auto-rejection limits can stop a position from exiting on bad news for several
  sessions.
- **Costs eat a small spread.** Lemma's batch costs are 0.40% fees plus 2 x 10 bps slippage per round trip
  ([[2026-11-27 Time-series tests on IDX]], Data and method). A spread under about 1% is gone before the first day.
- **Illiquid targets.** A tender on a stock with a thin float may not fill, and lots are 100 shares.
- **A floor is not a promise.** The price floor sets the minimum offer, not the market price; the market can trade
  above it when it expects a better bid.
- **Few events.** Mandatory tender offers on IDX are rare, so any test has a small sample. Treat a handful of cases
  as anecdote.

## Data required
Offer announcements with price, dates and the type of offer (IDX disclosures; `www.idx.id` answers scripts, while
`idx.co.id` refuses them, see [[2026-12-05 Strategies round 8, new sources and structure]], section 3), the OJK
regulation text, daily bars for each target from the 90 days before the news to settlement, and corporate actions on
the target.

## In Lemma
Measured in round 9 ([[2026-12-05 Quant concepts round 9]], section 3). A cash tender offer needs no short leg, so it fits IDX's long-only
account. 104 sourced IDX tender events; 29 design trades bought below the offer (2018-2026). Tendering at the offer won
29 of 29 at a median +1.6% over 42 days; three deals (MENN, TBIG, TPMA) carry the mean of +4.1%, and 17 outcomes are
assumed complete. Selling in the market on the last tender day: median −1.4%. About 3 trades a year, too small for the
swing target: not a strategy, nothing wired. Live source: www.idx.id `GetAnnouncement`, keyword "penawaran tender". The round 8 events scout (dividend run-up, new listings, LQ45
additions) built nothing: [[2026-12-05 Strategies round 8, new sources and structure]], section 3. A different kind of
IDX special situation, debt restructuring, is in [[Special Situations (PKPU)]] (context only).

## Sources (checked 2026-12-05)
- Mitchell, M. and Pulvino, T. (2001). Characteristics of Risk and Return in Risk Arbitrage. *Journal of Finance*
  56(6), 2135-2175. https://econpapers.repec.org/RePEc:bla:jfinan:v:56:y:2001:i:6:p:2135-2175 (abstract read: 4,750
  mergers, 1963-1998, about 4% a year excess return, resembles selling uncovered index puts).
- OJK Regulation No. 9/POJK.04/2018 on the Takeover of Public Companies. Official text (Indonesian):
  https://peraturan.go.id/files/ojk9-2018bt.pdf (read Arts. 14, 15 and 17a).
- ABNR (2018-09-05), OJK Issues New Regulation on Takeovers of Public Companies, for the date in force and the
  replaced rule (Bapepam-LK IX.H.1): https://www.abnrlaw.com/news/ojk-issues-new-regulation-on-takeovers-of-public-companies

## Links
[[Statistical Arbitrage]] · [[Convertible Arbitrage]] · [[Capital Structure Arbitrage]] · [[Index Rebalancing Effect]] ·
[[Cointegration and Pairs]] · [[Special Situations (PKPU)]] · [[Probability and Statistics for Trading]] ·
[[Quant]]
