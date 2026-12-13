# Addendum 1 to PREREG.md (written 2026-12-13 after the parent runs and before any gated version below was run)

What the parent runs showed (design data only used for the choices): ICT v2 has no state, side or UTC block with a positive
design mean (all 21 cells negative), so G_reg, G_fast, G_tod and G_all select nothing (side off; counted as evaluated,
empty). The vol gate (3x) is a real gate for ICT (removes 10.8% of trades; I3 run). The daily trend rules (Donchian v1, v3,
Squeeze) have vol, shared-label and fast-bear gates that remove under 5% of trades (0.0% / 0.1-2.8% / 0.0-0.3%): no-ops
under the prereg rule, reported as descriptive state tables, not counted. Crash Rebound v2: G_reg selects bear + mixed
(design +0.306R n=90, +0.385R n=108; bull -0.134R n=171), G_fast selects both states (no-op): C1 = bear + mixed, run.
Swing plans: the plan vol gate removes 0.0% (ATR% median 9%): no-op.

Round 2 (refinement, design only), additions:
- ICT vol multiple: the parent's design trades by (signal-bar ATR% / round-trip cost) show a monotone gradient. Candidate
  multiples {6, 12, 20} are scored on DESIGN parent trades (post-filter, n >= 100); the one with the highest design mean R
  is run through the engine as I6 (counted as 3 versions, one per candidate tried, 1 run). Validation is read once, for I6.
- ICT v3, v4, v5 parents (unchanged files, no gates, no controls) are run to show whether the family's cells differ from v2:
  3 versions. If a design-positive state appears in any of them, its gate is a further version (counted).
- Swing plans S2: the design-chosen per-side gate on the shared label and on fast-bear (P1f baseline, decision days
  2020-01..2021-12): from `p2` tables, swing longs have design-positive cells in every shared state (no shared-label gate),
  swing shorts have none (shorts off); this is run as one version on round 14.5's book machinery. The fast-bear version
  of the same rule (P3f) was measured by round 14.5 (validation -26 pp, not wired); cited, not re-counted.
- LDS and DNS: regime cells with fewer than 20 design trades cannot be chosen: LDS design cells bear 3, mixed 8, fast-ON 5;
  DNS has no design data. Descriptive tables only; L1/N1 are listed as "not choosable on design" and counted as 2 versions.
- Demo account for a version = `an.demo_row` (paper rule and risk.yaml-limits reading, 1% / 0.25%, 1x / 2x).

## Addendum 1b (written before running C2 and before reading the "design-best state" post-filters of the trend rules)
Alternative design-only choice rule, "best design state": the single shared-label state with the highest design mean R
(n >= 30, per side) is the only one kept. Run as an engine version for Crash Rebound (C2: mixed, +0.385R design) and as a
post-filter of the parent trades for Donchian v1 (D3), v3 (E3) and Squeeze (Q3). Counted as 4 versions. Same pass rule.

## Addendum 1c (written before running; fixed values, not chosen from data)
ICT v2 time stop in hours (the rule's own is 48 bars; the brief caps this round's LTF rules at 24h): I11 = 24 bars, I12 = 12
bars, `exit.time_stop_bars` overridden, everything else unchanged. The ledger (A40) tested time stops only on BTC/ETH/SOL and the
PIT top 10, so this is the first read on the PIT top 100. Controls only if a design mean R is above 0. Counted: 2 versions.
