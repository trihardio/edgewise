# Frozen before the second sample was downloaded (2026-12-22)

Rule: every Thursday 00:00 UTC, on every Polymarket question answered Yes or No, not sport, not five-minute up/down, listed 7+ days before its scheduled end:
if the last trade put YES at 5 to 50 cents, at least $200 has traded so far, 3 or more trades came in the last 7 days and the scheduled end is 2+ days away, buy NO. One buy a market, at most 3 markets an event, hold to the answer.
Fill: the next real taker trade on that side within 3 days, at its price; if none, last price plus 3 cents. Markets over $300,000: stored price plus 1 cent. Fee 5% x p x (1-p).

First sample (days 0-1 of every 8): about +4% a bet over 25 days, 1,560 events. Second sample: days 4-5 of every 8, events seen in the first sample removed.
Pass: average return a bet above 0 with event t above 2, both 2025 and 2026 above 0, and still above 0 when every fill is 1 cent worse.
