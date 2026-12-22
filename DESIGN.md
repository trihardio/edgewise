---
name: Edgewise
description: A graphite terminal for research and paper trading (D-216, 2026-12-22). Solid panels without outlines, one periwinkle brand ink, green and red for market direction only. The rules every screen follows are in ui/DESIGN.md.
colors:
  chrome: "#0b0b0d"
  bg: "#141417"
  panel-2: "#19191d"
  raised: "#1e1e23"
  ground: "#26262b"
  hover: "#232329"
  active: "#2d2d34"
  line: "#212126"
  line-strong: "#303037"
  line-hover: "#4a4a54"
  text-1: "#f3f3f5"
  text-2: "#c6c7ce"
  mute: "#9fa1ab"
  faint: "#8a8c97"
  accent: "#f3f3f5"
  accent-hover: "#ffffff"
  accent-press: "#cfd0d6"
  accent-wash: "#26262c"
  accent-rule: "#565661"
  on-accent: "#0d0d10"
  up: "#45cf9b"
  up-soft: "#8be0bf"
  up-wash: "#0b1c16"
  up-vol: "#1f4a3a"
  on-up: "#06140f"
  down: "#ff5c68"
  down-wash: "#260d11"
  down-vol: "#6b2228"
  chart-bg: "#05080f"
  chart-up: "#d4d4d4"
  chart-down: "#f23645"
  chart-crosshair: "#9598a1"
  chart-scale-text: "#b2b5be"
  chart-up-vol: "#3a3a3a"
  chart-down-vol: "#5e1c22"
  ind-1: "#ff7d89"
  ind-2: "#e3b46a"
  ind-3: "#86c3d6"
  ind-4: "#c9b6e4"
  claude: "#e69a74"
  brand: "#aebcff"
  data: "#79c6f7"
  data-2: "#a997f7"
  glow: "#f2c27a"
typography:
  figure-lead:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'Trebuchet MS', Roboto, Ubuntu, sans-serif"
    fontSize: "36px"
    fontWeight: 400
    lineHeight: 1
    letterSpacing: "-0.02em"
    fontFeature: "tnum"
  figure:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'Trebuchet MS', Roboto, Ubuntu, sans-serif"
    fontSize: "32px"
    fontWeight: 400
    lineHeight: 1
    letterSpacing: "-0.02em"
    fontFeature: "tnum"
  title:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'Trebuchet MS', Roboto, Ubuntu, sans-serif"
    fontSize: "16px"
    fontWeight: 600
    lineHeight: 1.4
  body:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'Trebuchet MS', Roboto, Ubuntu, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.4
  caption:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'Trebuchet MS', Roboto, Ubuntu, sans-serif"
    fontSize: "12px"
    fontWeight: 400
    lineHeight: 1.4
  label:
    fontFamily: "-apple-system, BlinkMacSystemFont, 'Trebuchet MS', Roboto, Ubuntu, sans-serif"
    fontSize: "11px"
    fontWeight: 600
    lineHeight: 1.4
    letterSpacing: "0.04em"
  mono:
    fontFamily: "ui-monospace, 'SF Mono', Menlo, monospace"
    fontSize: "12px"
    fontWeight: 400
    lineHeight: 1.5
rounded:
  panel: "0px"
  control: "4px"
  seal: "50%"
spacing:
  s1: "4px"
  s2: "8px"
  s3: "12px"
  s4: "16px"
  s5: "24px"
  s6: "32px"
  seam: "1px"
components:
  button-primary:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.on-accent}"
    rounded: "{rounded.control}"
    padding: "0 16px"
    height: "34px"
  button-primary-hover:
    backgroundColor: "{colors.accent-hover}"
  button-primary-active:
    backgroundColor: "{colors.accent-press}"
  button-quiet:
    backgroundColor: "{colors.bg}"
    textColor: "{colors.text-1}"
    rounded: "{rounded.control}"
    padding: "0 16px"
    height: "34px"
  button-quiet-hover:
    backgroundColor: "{colors.hover}"
  input:
    backgroundColor: "{colors.raised}"
    textColor: "{colors.text-1}"
    rounded: "{rounded.control}"
    padding: "0 10px"
    height: "34px"
  sidebar-item:
    textColor: "{colors.text-2}"
    rounded: "{rounded.control}"
    width: "44px"
    height: "46px"
  sidebar-item-current:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.on-accent}"
  table-row-selected:
    backgroundColor: "{colors.accent-wash}"
  seal:
    textColor: "{colors.accent}"
    rounded: "{rounded.seal}"
    size: "18px"
  seal-passed:
    backgroundColor: "{colors.up}"
    textColor: "{colors.on-up}"
  pill-open:
    backgroundColor: "{colors.up-wash}"
    textColor: "{colors.up-soft}"
    rounded: "{rounded.control}"
    height: "18px"
  pill-closed:
    backgroundColor: "{colors.down-wash}"
    textColor: "{colors.down}"
    rounded: "{rounded.control}"
    height: "18px"
---

> **Since 2026-12-22 (D-216) the current rules are in `ui/DESIGN.md` and the live values in `ui/src/styles/tokens.css`.** The colours
> above are taken from those tokens. The text below is the record of the D-134 look and of the parts that still hold (chart, motion, type).

> **2026-12-01, D-134: the look changed.** Rassam asked for a total rework after fourteen reference screens. The
> colours above are the new ones (read from `ui/src/styles/tokens.css`): a neutral black ground, white as the action
> ink, cyan and violet for data, red only for losses and the mark. The sidebar is gone: a top bar holds the sections,
> the app opens on a hub with a world map, and every screen is one centred column with a title strip, tiles and
> panels. **The rules every screen follows are in `ui/DESIGN.md`.** Where the text below says blue-black, red action
> ink, sidebar or small-caps labels, it describes the look before that day and is kept as the record.

# Design System: Edgewise

## Overview

**Creative North Star: "Two-Block Print"**

Edgewise is a personal trading terminal that looks like a two-colour print on dark blue stock. The ground is a blue-black, never neutral grey. Red is the first ink and the only brand and action colour. Celadon green is the second ink and appears only where a number is rising or a test has passed. Everything else is bone-coloured text on flat planes.

Panels are flat, square and meet at a 1px seam of `ground`. Depth comes from four tonal steps, not from shadows or rounded cards. Each screen has one large figure per panel set against 11 to 14px labels, so the eye finds the number first. Seals (round marks) carry evidence: a red ring until a test passes, a celadon disc once it does, and always with words beside them. The tone is a research desk, not a casino: evidence first, no hype.

The chart pane is a guest. It takes Rassam's own TradingView colours (grey up candles, red down, a `#05080f` ground) from the `chart-*` tokens and does not follow the app's red and celadon pairing.

**Key Characteristics:**
- Four ground depths, flat, split by 1px seams; no radius on panels.
- One brand and action ink (red); up and down are separate, market-only colours.
- The Mac system face for everything, tabular digits on every number.
- One large figure per panel.
- Round seals for evidence, always with words.
- Fixed Mac window: 38px top bar, 52px sidebar, 30px movers ticker on every screen, minimum 1100 by 700.
- No control places, sends or submits an order. The top bar says "Paper only".

## Colors

A blue-black with one red ink, one celadon, and a cool-white text ramp.

### Primary
- **Red** (`accent`, #ff5c6c): the brand seal (a plain disc), the current sidebar section as a solid block, primary buttons with dark `on-accent` text, focus rings, text selection, selected rows (`accent-wash` fill with an `accent-rule` edge), the unpassed seal ring and the "Paper only" badge. Hover is `accent-hover`, press is `accent-press`.

### Secondary
- **Celadon** (`up`, #7cc9a8): rising numbers, the passed seal (a disc with a `on-up` tick), the "Open" pill (`up-wash` ground, `up-soft` text).

### Tertiary
- **Market Red** (`down`, #f23645): falling numbers, the "Closed" pill, invalid input borders. It is the chart's red. The brand red (`accent`) is lighter and pinker, and the two are told apart by role: the brand red is only ever an action or a selection, `down` is only ever market data.

### Neutral
- **Chrome** (`chrome`, #04070e): top bar, sidebar and ticker; the deepest block.
- **Panel** (`bg`, #070b15): panels and table headers.
- **Side Block** (`panel-2`, #0a1020): the right-hand column of a screen, one plane lighter.
- **Raised** (`raised`, #0d1426): menus, dialogs, inputs.
- **Seam** (`ground`, #16213a): the window background showing through the 1px gaps between panels.
- **Hover / Active** (`hover` #121b31, `active` #1a2540): hovered and pressed or selected controls.
- **Hairlines** (`line` #121a2e inside panels, `line-strong` #1f2b46 on control borders, `line-hover` #2f4066 on hovered input borders).
- **Bone ramp** (`text-1` #e6eaf3 primary, `text-2` #b9c1d3 toolbar, `mute` #8e99b1 secondary, `faint` #77829b captions and icons).

### Scoped palettes (not part of the app system)
- **Chart pane:** `chart-bg`, `chart-up`, `chart-down`, `chart-crosshair`, `chart-scale-text`, `chart-up-vol`, `chart-down-vol` (Rassam's TradingView export, 2026-11-23). Another engineer owns the chart code and wires these tokens.
- **Indicator lines:** `ind-1` to `ind-4` (red, amber, sky, lilac).
- **Claude usage ring:** `claude` (#e69a74) at the foot of the sidebar only.
- **Desk scene:** monochrome ASCII on charcoal #1b1b1b, the owner's choice (D-014). Defined in its own `desk/scene.css`.
- **Workflow map node-kind colours and the heatmap's seven-step ramp:** local to those views. Their values were not extracted here.

### Named Rules
**The One Ink Rule.** Red is the only brand and action colour. Up and down are market data, never action, and never share a surface role with the brand.

**The Bone Verdict Rule.** Verdict words (REJECT, ITERATE) are bone text, never `down`. Red is for market numbers only.

**The Words Beside Colour Rule.** A seal, a pill or a colour change always comes with a word or a sign. Colour is never the only carrier.

## Typography

**Display, Body and Label Font:** the Mac system face (SF Pro via `-apple-system, BlinkMacSystemFont`, with Trebuchet MS, Roboto, Ubuntu, sans-serif behind it)
**Mono Font:** `ui-monospace, 'SF Mono', Menlo, monospace`, for prompt excerpts, conditions and file paths

**Character:** One native face so the app feels like part of the Mac. Hierarchy comes from size, weight and the contrast between a 32 to 36px figure and 11 to 14px labels. The owner rejected M PLUS 1 and confirmed the system face on 2026-11-23.

### Hierarchy
- **Figure Lead** (600, 36px, 1, -0.02em): the last price only.
- **Figure** (600, 32px, 1, -0.02em, tabular digits): the one large number in a panel.
- **Title** (600, 16px): notice headings.
- **Body** (400, 14px, 1.4): default text, buttons (600), table cells.
- **Caption** (400, 12px): table headers, small buttons, secondary lines.
- **Label** (600, 11px, +0.04em, uppercase, `faint`): panel headings, set with 18px above and 6px below.
- **Mono** (12px, 1.5): code-like text only.

### Named Rules
**The Tabular Rule.** Every number uses tabular digits (`.num`) so columns line up.

**The One Figure Rule.** One large figure per panel. A second large number means the panel is two panels.

## Layout

A fixed, single-window Mac layout. The body never scrolls; panes do. The shell is a grid: a 38px top bar, a 52px sidebar (sections on top, the Claude usage ring at the foot), the view area, and a 30px movers ticker along the bottom of every screen. The chart screen drops the sidebar and keeps the ticker. The Mac window minimum is 1100 by 700, and both 1440 by 900 and 1100 by 700 were rendered for review. The top bar is the window drag region on the desktop build, with 76px left padding for the window buttons.

Screens are made of panels meeting at a 1px seam (`--gap: 1px`). The right-hand column of a screen sits one plane lighter (`panel-2`). The widget panel is 300px, the icon strip 46px, the date-range bar 38px. Spacing is a 4px base (4, 8, 12, 16, 24, 32). Panel padding is generally 16px.

## Elevation & Depth

Flat by default. Depth is tonal: chrome, then panels, then the side block, then raised surfaces, each one step apart in lightness, with hairline seams instead of shadows or gaps. The only shadow is for things that float over content: menus, popovers and the usage card use `0 10px 28px rgb(0 0 0 / 0.55)` with a faint 1px red inner top highlight.

### Named Rules
**The Seam Rule.** Panels are separated by a 1px `ground` seam and a change of tone, never by a shadow or a card radius.

## Shapes

Panels are square (0px). Controls (buttons, inputs, segmented buttons, pills, table-adjacent chips) take a 4px radius. Seals and the brand mark are perfect circles: an 18px seal (a 54px large seal that holds the n/6 fraction on Home), and a 22px brand disc. Borders are 1px hairlines; the passed seal and the unpassed ring are 1.5px and 2px. Focus is a 2px `accent` outline with a 2px offset.

## Components

### Buttons
- **Shape:** 4px radius, 34px tall (28px small), 600 weight, 16px side padding.
- **Primary:** `accent` fill with `on-accent` text. Hover `accent-hover`, press `accent-press`. Disabled falls to `hover` fill and `mute` text.
- **Quiet:** 1px `line-strong` border, `text-1` text, 500 weight; hover `hover`, press `active`.
- **Press:** every pressable control scales to 0.97 on press (`--press`). State changes take 140ms on a strong ease-out. The full motion scale is under Motion below.

### Segmented control
- Buttons with 5px by 9px padding, `text-2` text; hover `hover`; pressed (`aria-pressed`) `active` with `text-1`.

### Inputs / Fields
- **Style:** `raised` fill, 1px `line-strong` border, 4px radius, 34px tall. Labels sit above at 11px in `mute`.
- **Focus:** the border turns `accent` (no outline). **Hover:** `line-hover`. **Error:** `down` border via `aria-invalid`.

### Navigation
- **Sidebar:** 48 by 46px items, 9.5px labels under icons, `text-2` at rest, `hover` fill on hover. The current section is a solid `accent` block with `on-accent` text. The usage ring in `claude` sits at the foot.
- **Top bar:** `chrome` ground, brand disc and name, a 220px search field, 34px toolbar buttons and the "Paper only" badge.

### Tables
- Sticky 12px `faint` headers on `bg`, 1px `line` rules, right-aligned numerics, `hover` on row hover, selected rows `accent-wash`.

### Seals and gate rows
- A seal is a ring in `accent` until its test passes, then a `up` disc with an `on-up` tick. When a backtest result lands, the six gate seals stamp in sequence 90ms apart. Gate rows are a 26px seal column, a label, and a value.

### Movers ticker
- 30px `chrome` strip with a 1px top hairline: symbol in `text-1` 600, price in `mute`, up and down in their market colours. It scrolls continuously, pauses on hover, and becomes a manual horizontal scroll under reduced motion.

### Pills
- 18px tall, 11px text, 4px radius. "Open" is `up-soft` on `up-wash`; closed is `down` on `down-wash`.

### Notices and skeletons
- Notices are left-aligned, 46ch max, a 16px bold heading over `mute` body. Loading uses a pulsing `hover` skeleton.

## Motion

Set by Rassam on 2026-11-27 (Decision Log D-083): smooth and quick, small things at half a second or less, large moments under one second. The scale lives in `ui/src/styles/tokens.css`; the shared rules live in `ui/src/styles/base.css`.

- **Scale:** `--fast` 140ms (hover, press, colour), `--dur-pop` 180ms (menus, popovers, the tab rule), `--dur-pane` 240ms (a screen or a tab panel arriving, tables and notices fading in where a skeleton stood), `--dur-overlay` 320ms (dialogs), `--dur-lead` 560ms (the equity curve drawing in from the left).
- **Curves:** `--ease` (strong ease-out) for anything that arrives or answers a press; `--ease-in-out` for something that travels. Never ease-in.
- **Properties:** transform, opacity and clip-path only.
- **Arrivals:** a screen and a tab panel rise 6px and fade in. Menus, popovers and dialogs grow from 0.97 at their top edge and leave in 140ms. The symbol search opens from the keyboard all day and stays instant.
- **Tabs:** one tab bar for every screen (`[role='tab']` in `base.css`). The selected tab is marked by its ink and a red rule that draws in under the word; the weight never changes, so the bar does not shift.
- **Authored moment:** the gate seals stamp in sequence, 90ms apart, each landing at 1.4 scale and settling as it fills.

### Named Rules
**The Move, Never Delete Rule (D-085).** A panel shows at most one sentence of prose. Method, sources and caveats go behind `Info` (a small button that opens a popover) or `More` (a fold opened in place), both in `ui/src/components/ui.tsx`. A tile has a label of at most four words, its value and one short note. Risk text on a plan (invalidation, the case against) is never folded away entirely.

**The Still Data Rule.** Rows, prices and chart marks never move for effect. Motion belongs to the frame around the data: panes, menus, seals.

## Do's and Don'ts

### Do:
- **Do** take every colour, size and space from `ui/src/styles/tokens.css`; nothing is hard-coded in a view.
- **Do** use `accent` for brand and action only: current section, primary button, focus, selection, selected row.
- **Do** set up numbers as tabular digits and give each panel one large figure.
- **Do** pair every seal, pill and colour change with a word.
- **Do** keep panels flat and square, split by the 1px `ground` seam.
- **Do** use the motion scale in `tokens.css` (see Motion): 140ms for state changes, 180ms for menus and tab marks, 240ms for a screen or tab panel arriving, 320ms for dialogs, 560ms for the one large moment. Scale pressables to 0.97 on press. Data never moves for effect. Reduced motion collapses all of it.

### Don't:
- **Don't** add any control that places, sends or submits an order. Live execution is off.
- **Don't** use `down` for verdict words, or `accent` for market direction.
- **Don't** add shadows or rounded cards to panels. Shadow is for floating menus only.
- **Don't** use pure white or pure black text or grounds; the ramp is cool white on blue-black.
- **Don't** apply the chart palette, the Desk scene palette or the heatmap ramp to ordinary app surfaces.
- **Don't** introduce a second display face. The system face stays.
