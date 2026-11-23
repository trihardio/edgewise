---
type: market
market: idx
tags: [market, idx]
updated: 2026-11-23
---
# IDX: Indonesia Stock Exchange

Config: `config/markets.yaml → idx`. Anything marked **VERIFY** must be confirmed against IDX / your broker
before Phase 2, because these rules change.

## Mechanics
- Currency **IDR** · timezone **WIB (Asia/Jakarta, UTC+7)**, one hour behind Kuala Lumpur
- **Lot = 100 shares** · settlement **T+2**
- Trading sessions, lunch break, pre-opening/pre-closing auctions, Friday schedule: **VERIFY**
- Tick size (fraksi harga), by price: < Rp200 → Rp1 · Rp200–<500 → Rp2 · Rp500–<2,000 → Rp5 · Rp2,000–<5,000 → Rp10 ·
  ≥ Rp5,000 → Rp25 (BEI Kep-00023/BEI/04-2016; checked 2026-11-24, no change found since)
- Auto-rejection (ARA/ARB) on the reference price (previous close), regular market, **as of 2026-11-24**:
  Rp1–10: ARA Rp1 / ARB Rp1 · Rp11–14: ARA 35% / ARB Rp1 · Rp15–200: ARA 35% / ARB 7% · >Rp200–5,000: ARA 25% / ARB 7% ·
  >Rp5,000: ARA 20% / ARB 7%. Limits snap to the tick grid (ARA down, ARB up), e.g. BBCA at 5,675 → ARA 6,800, ARB 5,300.
  Source: SK Direksi BEI Kep-00157/BEI/10-2026 (ARB 7% from 2026-10-19, replacing 15%) and the 2026-10-20 change
  for Rp11–14; minimum price Rp1 since 2026-09-28. **Valid until 2026-12-31**: from 2027-01-01 BEI makes ARB
  symmetric with ARA, so update `config/markets.yaml → idx.auto_rejection` then. History: ARB cut in April 2025.
  Coded in `src/edgewise/data/snapshot.py` (Home quote panel), tested in `tests/test_snapshot.py`.
- Special monitoring board / full call auction stocks trade differently: **VERIFY** current list and rules
- Short selling is effectively unavailable to most retail accounts, so treat the market as **long-only**
- Fees: broker-specific. Set them in config (placeholders: 0.15% buy / 0.25% sell)

## Data
- yfinance uses the `.JK` suffix (`BBRI.JK`). Check corporate-action adjustments and missing days.
- Disclosures: IDX keterbukaan informasi; KSEI ≥5% ownership reports
- Foreign flow and broker summary are widely watched locally. Access to broker summary data is limited.
- The heatmap's LQ45 list (`config/universe/lq45.csv`) comes from id.wikipedia.org/wiki/Indeks_LQ45; the page does not say which review period its table shows, so it can lag IDX's current list. IDX-IC sectors had no reachable source, so the heatmap groups by Yahoo Finance's sectors. IDX80 could not be sourced properly (2026-11-23).

## What moves IDX
Bank Indonesia rate decisions · USD/IDR · foreign flows · commodity prices (coal, nickel, CPO, gold) for
resource names · MSCI/FTSE index rebalances · dividend season · government/SOE policy.

## Strategy notes
- Round-trip costs (~0.4% with placeholder fees) kill most intraday scalps. Prefer swing/position timeframes.
- ARA/ARB limits create gaps that backtests must model (no fills beyond the limit).
- Liquidity varies hugely, so screen by average traded value first.
