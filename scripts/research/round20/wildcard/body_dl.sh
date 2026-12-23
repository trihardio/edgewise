#!/bin/sh
# Texts of the notices that change a trading rule (collateral ratio, borrowable coins, leverage tiers, funding clock, tick size). One at a time, slowly: the site answers 429 when hurried.
cd "$(dirname "$0")/data/notice" && mkdir -p body; A="User-Agent: paper-research-reader"
grep -iE "collateral ratio|margin tier|tick size|funding rate|funding interval|loanable|borrow|portfolio margin|price protect|contract size|position limit|maintenance margin|isolated margin|cross margin|new assets.*margin|seed tag|monitoring tag|circulat|token swap|redenominat|rebrand|contract swap|haircut|risk limit" 49.tsv > w0.tsv
{ grep -i "collateral ratio" w0.tsv; grep -iE "loanable|borrow|new assets" w0.tsv; grep -iE "margin tier|funding" w0.tsv; cat w0.tsv; } | awk -F'\t' '!s[$3]++' > want.tsv; wc -l < want.tsv
while IFS="$(printf '\t')" read -r c t code title; do f=body/$code.txt; [ -s $f ] && continue
  curl -s --compressed -m 40 --retry 6 --retry-delay 45 --retry-all-errors -f -H "$A" "https://www.binance.com/bapi/composite/v1/public/cms/article/detail/query?articleCode=$code" > b.tmp && jq -r -f ../../body.jq b.tmp > body/part && mv body/part $f; sleep 1.6
done < want.tsv; rm -f b.tmp; echo done $(ls body | wc -l)
