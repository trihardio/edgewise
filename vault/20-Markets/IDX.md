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
- Tick size (fraksi harga) by price band: **VERIFY**
- Auto-rejection limits (ARA/ARB) by price band: **VERIFY** (changed several times in recent years)
- Special monitoring board / full call auction stocks trade differently: **VERIFY** current list and rules
- Short selling is effectively unavailable to most retail accounts, so treat the market as **long-only**
- Fees: broker-specific. Set them in config (placeholders: 0.15% buy / 0.25% sell)

## Data
- yfinance uses the `.JK` suffix (`BBRI.JK`). Check corporate-action adjustments and missing days.
- Disclosures: IDX keterbukaan informasi; KSEI ≥5% ownership reports
- Foreign flow and broker summary are widely watched locally. Access to broker summary data is limited.

## What moves IDX
Bank Indonesia rate decisions · USD/IDR · foreign flows · commodity prices (coal, nickel, CPO, gold) for
resource names · MSCI/FTSE index rebalances · dividend season · government/SOE policy.

## Strategy notes
- Round-trip costs (~0.4% with placeholder fees) kill most intraday scalps. Prefer swing/position timeframes.
- ARA/ARB limits create gaps that backtests must model (no fills beyond the limit).
- Liquidity varies hugely, so screen by average traded value first.
