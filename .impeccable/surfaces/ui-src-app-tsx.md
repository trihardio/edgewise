---
version: 1
slug: "ui-src-app-tsx"
primary_target: "ui/src/App.tsx"
related_targets: ["ui/src/views","ui/src/chart","ui/src/desk","ui/src/heatmap","ui/src/styles/tokens.css"]
---

# Terminal app shell and the six shipped screens

Scope: `ui/src` after Decision Log D-012 (2026-11-23). Mode: Operate.
Audience and job: one trader (Rassam) at his Mac, taking a trade idea to a sized, checked plan backed by a backtest. Nothing here sends an order.
Constraints: keep every screen and behaviour of D-011 (Home, Chart in TradingView's Supercharts layout, Heatmap, Strategy Tester, Trade Plan, Desk with workflow map, Claude usage ring, `docs/keyboard-shortcuts.md`); the chart pane uses Rassam's TradingView colours (`--chart-*`); the Desk scene keeps its monochrome ASCII direction; Mac window minimum 1100x700. The card dashboards and cute robots in `ui/references/avoid/` stay rejected.
Unresolved: product name (one line in `config/settings.yaml`).

## Direction contract

THESIS: Evidence is visible before reward. Every plan and strategy carries round seals that are stamped only for the tests it passed. It refuses TradingView's anonymous black-and-blue chrome and any buy/sell order form.

OWN-WORLD: A warm near-black that carries a trace of pastel red, in three flat depths: `--chrome` #090708 for the top bar and sidebar, `--bg` #0e0b0c for panels, `--raised` #171314 for menus and inputs, split by 1px `--ground` #2a2225 seams with no panel corners. Pastel red `--accent` #ff5c6c is the one brand and action ink (brand seal, current section block, primary buttons, focus, selection, tab marks, the ring of an unpassed seal). Celadon `--up` #7cc9a8 stamps passed seals and gains; the chart's red `--down` #f23645 marks losses. Warm bone text. The Mac system face (SF Pro) with tabular digits; one large figure per panel against 11 to 14px labels. 4px control corners, no shadows except popovers.

STORY: He reads the market, opens a chart, sees what he would risk and whether the evidence supports it, then adjusts the plan or runs the test.

FIRST VIEWPORT: Home. 38px top bar on the deepest ground (pastel seal and name, search, session states with words, clock, "Paper only" in a pastel outline). 52px sidebar with the current section as a solid pastel block and the Claude usage ring at its foot. Markets list on the left; Continue, Strategy tests (verdict word and seal) and Desk lists on the right.

FORM: Two-Block Print (indigo and beni woodblock print), reworked: the indigo ground is replaced by a warm near-black at Rassam's request (v1 navy was "not dark enough"), the font by the system face (M PLUS 1 was rejected). seed:69f6d5fb23e90549 (the original roll Rassam chose in D-010; pinned by his words on 2026-11-23: "the previous design was better", "tint of pastel red"). Signature: gate seals stamp in sequence when a result lands. Motion (changed 2026-11-27, D-083): the scale in `tokens.css`; screens, tab panels and overlays arrive in 180 to 320ms; data never moves; pressable controls give `scale(0.97)`.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
