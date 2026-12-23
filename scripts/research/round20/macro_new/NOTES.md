# macro_new notes (round 20)
Agent 1 (09:50-10:43, connection lost) and agent 2 (from about 13:00). Transcript of agent 1: results/transcripts.json.
## Data on disk (data/)
- `bis_*.parquet`: policy rates, CPI, real exchange rates, daily dollar rates (26 currencies, some from 1990). `events.parquet`, `lse/calendar.parquet`: LSE economic
  calendar with consensus, Dec 2016 to Dec 2026. `usdm.parquet` US drought by state. `cpc_dd.parquet` US gas-weighted degree days 1981 on.
- `esmis_*.json` USDA release dates. `raw/om` Open-Meteo weather (17 of 33 places so far). `raw/iem` CPC 6-10 day outlook text to April 2008.
- `lse/*.parquet`, `m5_*.parquet` 5-minute bars 2017 on for gas, oil, FX majors, ES, NQ.
- EIA petroleum weekly levels: DBnomics answers 500 or times out, eia.gov refuses scripts. Calendar changes 2017 on are the substitute.
## Found by agent 1
- FX by policy rate plus 12-month policy rate change (`t_fx2/3.py`): net Sharpe 0.95 over 26 currencies, 1.26 since 2018. Real rate, REER value, momentum: weak or negative.
- Economic surprises to currencies and futures (`t_fx1`, `t_ms1`): nothing after costs. EIA gas release first 5 minutes (`eia_id.py`): no t above 2.1.
## Found by agent 2 (net Sharpe; signal at close t, filled at close t+1)
- Gas storage and weather-adjusted tightness (`t_ng1/2.py`): all 14 storage versions but one positive; composite 0.60 over 2012-26, 0.2% of circular shifts as good. 2016-20 negative.
- Observed degree days, GFS forecast revisions 2021 on (`t_gfs.py`), world growing-region rain and heat (`t_wx1.py`): priced already, about zero.
- US drought rising 4-13 weeks to grains: 0.25-0.40. USDA report day drift 0.2-0.3. Weather premium short: 0. El Nino: 0. Petroleum stocks against the season: wrong sign.
- Policy-rate currency book survives roubles and 2x costs (0.92-1.02), but all of it is carry; with 17 broker currencies 0.43. Export prices add nothing.
- Dry-bulk shares lead oil (0.6-0.9), nothing else. Freight ETF trend 0.4-0.7. Rupiah timing: nothing beats always holding rupiah (0.22).
- Open-Meteo daily limit used up on 2026-12-23: cotton weather and ten forecast cities missing. Not needed: weather is priced.
## Agent 3 (21:10 on)
- Agent 2's later work (after 14:09): currency grid of 105 rules chosen by year (`t_fx6.py`, best 5 rolling 0.88, 1.4% a year at 1x), share-price leads (`t_lead.py`, dry-bulk to oil 0.78, alpha t 3.2),
  WASDE tables (`t_wasde.py`, nothing), river level (nothing), spread-out book (`mix2.py`: chosen by year 0.68, 0.36 at 2x costs, 0.99 since 2018).
- Carry is really paid: futures against my currency returns differ by 0-1% a year, reais -2.7% (`t_carrycheck.py`).
- Gas tightness to shares (`t_gasstk.py`, 120 versions): US producers less S&P 0.71, Canadian 0.71, coal 0.77 (2017 on), 0 of 250 shifted signals as good, still 0.65 four weeks late, 0.63 at 2x. One bet, drawdown 45-55%.
- Running: USDA cold storage and cattle on feed texts 1995 on (`f_usda2.py`, raw/cold, raw/cof), to test stocks against the season on hogs, cattle, butter, cheese, juice and meat shares.
- **Export sales (new find, about 21:25).** USDA weekly export sales 1990 to June 2025 from archived copies (`f_esr.py`, `p_esr.py`; data/raw/esr, esr.parquet). Sales, shipments and unshipped sales against the same
  weeks of the five years before (`t_esr.py`, `t_esr2.py`): all 14 versions positive, net Sharpe 0.80 on 8 crops 1994-2025 (0.62 / 1.17 / 0.57 by period), 0 of 200 shifted signals as good, alpha to price trend t 4.5,
  0.71 two weeks late, 0.63 at 2x costs. FROZEN before fetching July 2025 on: rule "mean of all" of `t_esr.py`, equal weight on CORN SOYBEAN SOYMEAL SOYOIL WHEAT REDWHEAT COTTON2 RICE.
  Fresh proof = July 2025 to December 2026 from the USDA FAS open data service (`f_esrapi.py`, public DEMO_KEY, 10 calls a window, so slow). Live source later: the same service (free key, Rassam's call) or the weekly report page.
- Gas book on one account (`t_gasbook.py`): rolling 0.6, about 5% a year at 9% vol, 2017 lost 24%.
- Fresh proof of the frozen export rule: about zero (July 2025 to October 2026, 280 days, 0.02; the free key gave only marketing year 2026); beef and pork sales: -0.02. So the crop result is 0.8 found, not confirmed.
- Cold storage (`p_cold.py`, `t_cold.py`): scarcity has the right sign gross nearly everywhere, too weak or too dear (butter 0.9 gross, -1 net). Hogs on pork stocks against last year 0.52. Cattle on feed: still downloading, optional.
- `mix3.py`: all families, 577 versions, chosen each January: 0.95 (2008-26), 0.60 at 2x costs, 0.86 without its best year, 1.35 since 2018. Exports 0.80, currencies 0.62-0.73, freight 0.65, share leads 0.6, gas 0.45; crops weather, rates, oil, rupiah, meat about zero or worse.
- Next: `phys.py`, the same with real positions in notional (crops on export sales, gas tightness, share leads), rolling choice, 1x gross.
- **`phys.py` works (about 21:40):** physical book = crops on export sales + gas and gas shares on tightness + commodities on shipper, digger and burner shares. Rolling, real positions. At most 1x gross: 6.3% a year over bills, 7.9% vol,
  Sharpe 0.81, drawdown 14.9%, 0.64 at 2x costs, 0.72 without 2007. 2015-26 0.96. With currencies 0.97 (needs 3.6x gross). Export numbers were not rewritten later: 99.4-100% equal to archived copies of 2004, 2010, 2017, 2022 (`f_esrold.py`).
- Next: LME metal stocks (westmetall) as one more "stocks against the norm" sleeve, luck checks (shifted signals through the whole procedure, long-only basket), report.
- LME warehouse stocks and nearby tightness, six metals 2008 on (`f_lme.py`, `t_lme.py`): nothing (rolling -0.14). Cattle on feed as printed (`t_cof.py`): nothing (best 0.12).
- Now: `phys2.py` luck checks, ETF version, leverage table, returns files; then `mix3.py` again with these two failures in it; then report.md.
- **Done 22:06.** report.md written. Claim: Physical book (`phys.py`, `phys2.py`, returns_physical_book.csv). Shifted-signal check 0 of 60, best 0.36 against 0.81. Whole lab with all failures (`mix3.py`) 0.87, 0.54 at 2x.
  Clean fresh read of the export rule: -0.06 (average of live crops) or 0.64 (fixed eighths), July 2025 to October 2026. Open: export sales after the 2025/26 marketing year (10 calls a day on the public key).
