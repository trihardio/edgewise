---
type: concept
status: draft
family: Classical
aliases: ['PKPU', 'Debt restructuring', 'Going concern', 'Special notation', 'Papan Pemantauan Khusus', 'Full call auction', 'Distressed equity']
detector: edgewise.data.notations:flags (listing board and special notations, loaded 2026-11-26)
tags: [concept, idx, fundamentals, restructuring, risk]
source: claude
updated: 2026-11-26
---
# Special Situations (PKPU)

## Definition
A stock whose price depends on a legal or financial event, not on the running of the business. On IDX the common
case is **PKPU** (Penundaan Kewajiban Pembayaran Utang, suspension of debt payment obligations) under Law 37/2004:
a court-supervised pause in which the debtor offers creditors a composition plan. The plan can cut debt, stretch
it, or turn it into shares. Shareholders gain when debt is cut without new shares, and lose when debt becomes shares.

The VIVA memo ([[Analyst Report Playbook]]) is the worked example: a Rp1.27T gain from a cancelled facility made the
year look very profitable while about Rp3.42T of restructured claims remained, settlement could be in cash or in new
shares or subsidiaries' shares, and the auditor reported material uncertainty about going concern.

## How PKPU runs (Law 37/2004, as described by the sources below)
- A provisional PKPU lasts at most **45 days** from the court's decision.
- A permanent PKPU, if creditors approve it by vote, runs at most **270 days from the provisional decision**, the 45
  days included.
- Creditors vote on the composition plan (the quorum is in Article 281; the exact majorities were not confirmed from
  the pages opened, check the statute). The court then ratifies it (homologation) and it binds the creditors.
- If the permanent PKPU is not granted in time, or the plan is rejected or later annulled, the debtor is declared
  bankrupt.

## How the exchange marks these stocks
Special notations are letters after the ticker. As reported in August 2026: **M** = a PKPU petition, **B** = a
bankruptcy petition, **L** = financial statements not filed, **X** = on the special monitoring board (Papan
Pemantauan Khusus). **E** (negative equity), **D** (disclaimer opinion), **A** (adverse opinion) and **S** (no
revenue) are being removed with effect 30 November 2026 because the monitoring board's criteria already cover them;
a new **P** was added on 3 August 2026 (its meaning was not found in the pages opened). The monitoring board's rules
(Peraturan I-X) changed again on 28 September 2026: four of the eleven criteria were removed and the fundamental ones,
negative equity among them, were kept. The current list must be read on the exchange's site.

## Loaded in Edgewise (2026-11-26)
Code: `src/edgewise/data/notations.py` (`load`, `flags`, `special`, `MEANING`); cache `data/cache/stock/notations.json`, one day.
Both URLs answered 200 to a plain request (User-Agent "Edgewise"), fetched 2026-11-26 (notation rows dated 2026-11-25).
- `https://www.idx.id/primary/StockData/GetSecuritiesStock?start=0&length=9999&board=` gives the listing board per stock
  (field `ListingBoard`, 944 rows). `ListedCompany/GetCompanyProfiles` (field `PapanPencatatan`) gives the same board.
- `https://www.idx.id/primary/ListedCompany/GetSpecialNotation` gives the notation letters per stock (109 stocks, one answer).
  The daily `GetStockSummary` field `Remarks` is a position code string, not used.
- Not found (302 redirect, no data): `ListedCompany/GetNotasiKhusus`, `StockData/GetSpecialNotation`, `StockData/GetNotasiKhusus`,
  `ListedCompany/GetSpecialNotations`, `Home/GetSpecialNotation`.

**Boards (945 tickers in the table):** Pengembangan 550, Utama 292, Pemantauan Khusus (special monitoring) 58, Akselerasi 42,
Ekonomi Baru 1, no board 2 (MBMA, GOTOM).
Special monitoring board, first 15: ABBA, ACST, ARTI, BATA, BIKA, BIMA, BTEL, CANI, CBRE, CMPP, CNKO, COAL, DEAL, DIGI, ETWA.

**Notations, stocks per letter (first 15, A to Z):**
- X 59: ABBA, ACST, ARTI, BATA, BIKA, BIMA, BOSS, BTEL, CANI, CBRE, CMPP, CNKO, COAL, DEAL, DIGI
- L 50: ALTO, ARKA, ARMY, BAPI, BEBS, BHAT, BIKA, BOSS, BTEL, CBMF, COAL, CPRI, DEAL, DPNS, DPUM
- E 46: ABBA, ACST, ARTI, BATA, BIKA, BOSS, BTEL, CANI, CBRE, CMPP, CNKO, DEAL, DIGI, ETWA, FLMC
- Y 44: ALTO, ARKA, ARMY, ARTI, BEBS, BHAT, BIKA, BTEL, CBMF, COAL, CPRI, DEAL, ETWA, GAMA, HITS
- M 14 (PKPU petition): ACST, ADES, ADHI, ALTO, ETWA, HILL, HKMU, HOTL, MSKY, POLY, PTDU, SHID, TAYS, WEGE
- F 11: BATA, DEFI, GGRP, GOOD, ISSP, KBRI, LION, LTLS, MRAT, SCNP, SMGR
- S 10: BOSS, COAL, GTBO, KBRI, LCKM, MENN, MTPS, OCAP, TGRA, TOPS
- D 8: BIMA, CANI, HKMU, KAYU, OCAP, PMMP, POLY, ZINC
- B 4 (bankruptcy petition): BOSS, DEAL, TOPS, ZBRA
- A 3: HOME, INRU, PURE
- N 2: GOTO, GOTOM; C 1: WIKA; I 1: BUKA; P 0.
- L means the latest financial statements on file are for an old period (late filing), not "never filed".
- Distress set used by `special()` (every letter except N and I): 106 tickers.
- X and the monitoring board agree except BOSS (X on 25 Nov, board still Pengembangan on 26 Nov): a one-day lag between the two answers.
- VIVA: board Pengembangan, notation L. SINI, WIFI, INOV: Pengembangan, no notation, not on the monitoring board.

**What "P" means:** the company has not met the minimum free float needed to stay listed (Rule I-A; Rule I-V for the Acceleration
board). Added 3 August 2026. Phased in: Acceleration board from 30 Nov 2026, Main and Development boards from 30 Apr 2027, so
no stock carries P yet. E, D, A, S are removed with effect 30 Nov 2026. Sources: detik
https://finance.detik.com/bursa-dan-valas/d-8602467/saham-belum-penuhi-free-float-dapat-notasi-p-ini-rinciannya and Katadata
https://katadata.co.id/finansial/bursa/6a717e12a99ad/bei-tambah-tato-p-bagi-emiten-kurang-free-float-4-notasi-dihapus-apa-dampakya
(the dates are Katadata's wording; the exchange's own circular was not opened; bisnis.com refused the fetch with 403 and was skipped).

**Could not load:** the exchange's own circular text; 10 codes with an empty board in the company list (BOLD, DR, HD, IJEE, MPMF, POST,
SMFP, XMGB, YU, ZP) are missing from the securities list, so their board is unknown; notation history (only today's state is published).

## Objective detection rule
Not codified. Until the notation list is loaded, the proxy is [[Balance Sheet Stress]] and [[Earnings Quality]]:
owners' equity at or below zero, a large one-off gain in the profit, and liabilities several times the market value
together mark a likely special situation. The Research Analyst must then read the filing.

## Parameters
None.

## Variants and where schools disagree
The memo's rules for valuing one:
- Do not capitalise the gain. Value the business on profit without it.
- Count restructured payables as debt ("obligation-adjusted" enterprise value).
- Parent equity, not total equity: minority interests can make total equity look positive.
- A clean audit opinion can sit beside a going-concern paragraph. Read both.
- The order of events matters more than the final outcome: (1) revenue stops falling for two quarters, (2) margin
  and cash from operations reach a stated floor, (3) the restructured balance falls and parent equity turns positive,
  (4) only then does a price breakout confirm. A rally before step 3 is a story.
- Size small, no leverage, and write the level that voids the thesis before buying.
- **"Optionality is not probability."** A small market value under a large debt gives a large upside only if the
  settlement moves value towards the old shareholders.

## Pitfalls
- A stock on the monitoring board can trade by call auction only, with different liquidity and price limits. Check the
  board before planning an entry.
- Scenario probabilities in such memos are judgement, not statistics (the VIVA memo says so: bear 45%, base 40%,
  bull 15%).
- The outcome on 2026-11-25: VIVA closed at 28, below the memo's "thesis void" level of 35 seven weeks after it was
  written at 42. The memo's stance was watchlist, not buy, which is the point of the method.

## Data required
The exchange's special-notation and monitoring-board lists (public on www.idx.co.id, not loaded yet), court filings,
the audited report's going-concern note and key audit matters.

## Used by
- The Research Analyst (fundamentals subagent) and the Screener's junk filter, as context.
- [[Balance Sheet Stress]] · [[Earnings Quality]] · [[IDX]]

## Sources (opened 2026-11-26)
- PKPU: [Chambers Insolvency 2026, Indonesia](https://chambers.com/practice-guides/guides/insolvency-2026/indonesia/law-and-practice), [Hukumonline on provisional and permanent PKPU](https://www.hukumonline.com/klinik/a/perbedaan-proses-pkpu-sementara-dan-pkpu-tetap-lt5ade9a469d120), [Milbank overview](https://www.milbank.com/a/web/150985/Overview-of-Insolvency-Restructuring-Regime-in-Indonesia-REDD.pdf)
- Notations: [Bisnis, 3 Aug 2026](https://market.bisnis.com/read/20260803/7/1993246/bei-rombak-notasi-khusus-emiten-ada-4-kode-dihapus), [Kontan](https://investasi.kontan.co.id/news/mulai-hari-ini-bei-terapkan-notasi-khusus-baru-pada-kode-saham-ini-penjelasannya), [IDX Channel](https://www.idxchannel.com/market-news/memahami-definisi-notasi-khusus-investor-wajib-tahu)
- Monitoring board: [Bisnis, 28 Sep 2026](https://market.bisnis.com/read/20260928/7/2007687/bei-ubah-ketentuan-papan-pemantauan-khusus-fca-berlaku-hari-ini-289), [IDX Channel on the removed criteria](https://www.idxchannel.com/market-news/bei-rombak-aturan-papan-pemantauan-khusus-4-kriteria-ini-dihapus)
