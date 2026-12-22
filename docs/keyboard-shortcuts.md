# Keyboard shortcuts (copied from TradingView)

The Edgewise desktop app uses TradingView's keyboard shortcuts so muscle memory carries over.
Written 2026-11-23. Implemented in `ui/src/lib/keymap.tsx`; the in-app sheet (⌘/) is generated from that file.

## Sources (read 2026-11-23)

1. Advanced Charts docs, "Keyboard shortcuts":
   https://www.tradingview.com/charting-library-docs/latest/getting_started/Shortcuts/
   It has one column in Windows notation and says "On macOS, you can use ⌘/⌥/⇧ instead of Ctrl/Alt/Shift."
   The Mac keys below are that substitution.
2. TradingView support, "Desktop app keyboard shortcuts":
   https://www.tradingview.com/support/solutions/43000623399-desktop-app-keyboard-shortcuts/ (gives macOS keys).
3. TradingView blog, "New shortcuts to access Rectangle and shortcuts list" (2023-12-13):
   https://www.tradingview.com/blog/en/new-shortcuts-rectangle-shortcuts-list-42318/
4. Not readable: https://www.tradingview.com/support/shortcuts/ (the full hotkey list) renders in JavaScript
   and returned no shortcuts. Shortcuts that appear only on that page are missing here.

## Status column

- **v1**: the feature is in the first version (chart + watchlist, backtests, trade planner; see `PRODUCT.md`).
- **later**: the feature is not in v1 (drawings, layouts, multi-chart, indicators picker). Keep the key reserved.
- **never**: excluded on purpose. Do not bind.

## App (Electron menu)

| Action | Mac | Status | Source |
|---|---|---|---|
| Show keyboard shortcuts | ⌘ / | v1 | 3 |
| Open Settings | ⌘ , | v1 | 2 |
| Reload | ⌘ R | v1 | 2 |
| Close window | ⌘ W | v1 | 2 |
| Quit (keep window arrangement) | ⌘ Q | v1 | 2 |
| New window | ⌘ N | later | 2 |
| New tab / duplicate tab | ⌘ T / ⌘ U | later (no tabs in v1) | 2 |
| Reopen closed tab | ⇧ ⌘ T | later | 2 |
| Next / previous tab | ⌃ Tab / ⌃ ⇧ Tab | later | 2 |
| Go to tab 1–8 / last tab | ⌘ 1–8 / ⌘ 9 | later | 2 |

## Chart

| Action | Mac | Status | Source |
|---|---|---|---|
| Command line; on the chart, quick search (symbol) | ⌘ K | v1 | 1 |
| Open or close the Screener popup (Lemma's own, works on every screen) | ⌘ J | v1 | Lemma |
| Change symbol | start typing a symbol name | v1 | 1 |
| Change interval | type a digit, or `,` | v1 | 1 |
| Undo / Redo: drawing changes and symbol changes | ⌘ Z / ⇧ ⌘ Z (⌃ works too) | v1 | 1 |
| Move 1 bar left / right | ← / → | v1 | 1 |
| Move further left / right | ⌘ ← / ⌘ → | v1 | 1 |
| Zoom in / out | ⌘ ↑ / ⌘ ↓ | v1 | 1 |
| Scroll chart left/right | ⇧ + mouse wheel | v1 | 1 |
| Zoom focused area | ⌘ + mouse wheel | v1 | 1 |
| Go to date | ⌥ G | v1 | 1 |
| Snapshot (TradingView: URL to clipboard; Edgewise: image to clipboard) | ⌥ S | v1 | 1 |
| Reset chart | ⌥ R | v1 | 1 |
| Invert price scale | ⌥ I | v1 | 1 |
| Log scale on/off | ⌥ L | v1 | 1 |
| Percent scale on/off | ⌥ P | v1 | 1 |
| Add symbol to watchlist | ⌥ W | v1 | 1 |
| Maximize / collapse pane | double-click / ⌘ + double-click the pane | later | 1 |
| Keyboard navigation | ⌥ Z | later | 1 |
| Open indicators | / | later | 1 |
| Load / save chart layout | . / ⌘ S | later | 1 |
| Switch chart / reverse | Tab / ⇧ Tab | later (multi-chart) | 1 |
| Maximize chart | ⌥ Enter or ⌥ + click | later (multi-chart) | 1 |

## Watchlist

| Action | Mac | Status | Source |
|---|---|---|---|
| Next symbol | ↓ or Space | v1 | 1 |
| Previous symbol | ↑ or ⇧ Space | v1 | 1 |
| Select next / previous | ⇧ ↓ / ⇧ ↑ | v1 | 1 |
| Select all | ⌘ A | v1 | 1 |

## Drawings

Lightweight Charts has no built-in drawing tools; Edgewise draws its own (`ui/src/chart/`). Bound today: ⌥ T, ⌥ H, ⌘ ⌥ H,
Esc (cancel a half-drawn line), Delete (remove the selected drawing). Tools without a key yet, or not built: see the status column.

| Action | Mac | Source | Status |
|---|---|---|---|
| Trend line | ⌥ T | 1 | v1 |
| Horizontal line | ⌥ H | 1 | v1 |
| Vertical line | ⌥ V | 1 | later |
| Cross line | ⌥ C | 1 | later |
| Fib retracement | ⌥ F | 1 | later |
| Rectangle | ⌥ ⇧ R | 1, 3 | later |
| Square / circle | hold ⇧ with Rectangle / Ellipse | 1 | later |
| 45° or horizontal | hold ⇧ with Trend line / Channel | 1 | later |
| Hide all drawings | ⌘ ⌥ H (see conflicts) | 1 | v1 |
| Copy / paste object | ⌘ C / ⌘ V | 1 | later |
| Clone drawing | ⌘ + drag | 1 | later |
| Select several | hold ⌘ + click | 1 | later |
| Move selected drawing | arrow keys | 1 | later |
| Lock axis while dragging | drag + ⇧ | 1 | later |
| Magnet on/off while moving a point | ⌘ + move a point | 1 | later (toolbar magnet: v1) |
| Partial erase | Eraser + ⌘ | 1 | later |
| Measure | hold ⇧ + click | 1 | later (toolbar measure: v1) |
| Gann box fixed increments | hold ⇧ | 1 | later |

## Never: order shortcuts

TradingView's Trading Platform binds ⇧ B / ⇧ S (market buy/sell), ⇧ ⌥ B / ⇧ ⌥ S (limit buy/sell),
⌘ + click DOM (stop order) and ⇧ ⌥ C (center DOM). Edgewise does not bind them: live execution is off and
no screen may send an order (`CLAUDE.md`, `PRODUCT.md`). Leave these keys unbound so a habit press does nothing.

## Implementation notes for the app

- **Match on `event.code`, not `event.key`, for ⌥ shortcuts.** On a Mac, ⌥ T types `†`, so `event.key` is
  `†`, not `t`. TradingView made the same move: since Advanced Charts v31 shortcuts are key-code based (source 1).
- **Do not use ⌃ for chart navigation.** macOS uses ⌃ ↑ (Mission Control), ⌃ ↓ (App Exposé) and ⌃ ← / ⌃ →
  (switch Spaces) by default. That is why the Mac column uses ⌘, as source 1 says.
- **⌘ ⌥ H conflicts** with the standard macOS "Hide Others" menu item. When drawings arrive, either drop
  "Hide Others" from the Electron app menu or pick another key for "Hide all drawings".
- **Skip chart shortcuts while a text field has focus**, or "start typing a symbol" and ⌘ ← steal input.
- Lightweight Charts calls that cover the v1 chart rows: `timeScale().scrollToPosition()`,
  `timeScale().setVisibleLogicalRange()`, `timeScale().resetTimeScale()`, `priceScale().applyOptions({ mode, invertScale })`
  with `PriceScaleMode.Logarithmic` / `PriceScaleMode.Percentage`, and `chart.takeScreenshot()`.
  Check each against the installed version when the UI is built.
- Keep the table in one keymap module so the ⌘ / sheet is generated from it, not typed twice.
