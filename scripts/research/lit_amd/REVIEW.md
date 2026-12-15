# Independent code review (Opus subagent, read-only, 2026-12-13, after rounds 1-2, before any validation read)

Summary of its report (full findings; numbers are its own short reruns on NQ design data 2017-2022):

- No lookahead found in the signal path (detector, dE/e_start/e_end, window masks, session open, daily trend keys,
  SMT partner windows, POI FVG check, long mirror, bootstrap, verdict, regime split).
1. Targets filled on a touch while E1 entries need a one-tick trade-through (sim.py). NQ finalist "stack": 3 of 30
   target exits only touched; with trade-through targets its design mean goes 0.166 → 0.1334 (n=69).
2. Controls (round3.py) ran without the finalist's break-even and without the L7 cost-share cap: random control
   −0.118 → −0.088 with the cap (about 0.03R too easy); shift control −0.057 → −0.128 with break-even.
3. E2/E3 under W_ny also required the decision bar inside 08:30-11:00, which PREREG does not say (NQ E2_ny design:
   −0.1497 as coded vs −0.1563 under the PREREG reading).
4. Events confirmed right before a gap traded after it (gap at e_start-1 missed): 140 of 26,783 NQ design events.
5. Two rare fill paths used prices the bar never traded (market fill bar opening beyond the target booked at the
   target; an E1 limit gapped through booked at its level); both push R down.
6. SMT lever judged against E1's mean when the pick was E1 (entry change mixed with the SMT effect).
7. Crypto 15m tick = 1e-4 x median close of the whole split (future bars); meme category is today's list;
   perp_members_100.json construction not audited.
8. stats.py drawdown peak starts after the first trade (understates drawdown when losses come first); L8 trend drops
   signals in the first ~50 days of a split (7-day warm-up).

All were fixed before any validation read; see DEVIATIONS.md D2.
