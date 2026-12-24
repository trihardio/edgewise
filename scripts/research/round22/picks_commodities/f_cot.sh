#!/bin/sh
# CFTC disaggregated futures-only positions, 2006 on, one small request a market (public reporting service, crawl delay 1 s)
cd "$(dirname "$0")/data" && mkdir -p cot && cd cot
S='report_date_as_yyyy_mm_dd,open_interest_all,prod_merc_positions_long,prod_merc_positions_short,swap_positions_long_all,swap__positions_short_all,m_money_positions_long_all,m_money_positions_short_all,other_rept_positions_long,other_rept_positions_short,nonrept_positions_long_all,nonrept_positions_short_all'
while read n c; do
  [ -s $n.csv ] || curl -sSf -G -m 60 -A paper-research-reader --data-urlencode "\$select=$S" --data-urlencode "\$where=cftc_contract_market_code='$c'" --data-urlencode '$order=report_date_as_yyyy_mm_dd' --data-urlencode '$limit=3000' https://publicreporting.cftc.gov/resource/72hh-3qpy.csv -o $n.tmp && [ -s $n.tmp ] && mv $n.tmp $n.csv
  echo $n $(wc -l < $n.csv) $(sed -n 2p $n.csv | cut -c1-12) $(tail -1 $n.csv | cut -c1-12); sleep 1.2
done <<X
CORN 002602
SOYBEAN 005602
WHEAT 001602
REDWHEAT 001612
SOYMEAL 026603
SOYOIL 007601
OATIES 004603
RICE 039601
COCOA 073732
COFFEE 083731
COTTON2 033661
SUGAR11 080732
OJ 040701
LIVECOW 057642
LEANHOG 054642
FEEDCOW 061641
GOLD 088691
SILVER 084691
COPPER 085692
PLAT 076651
PALLAD 075651
CRUDE_W 067651
HEATOIL 022651
GAS_US 023651
GASOILINE 111659
X
