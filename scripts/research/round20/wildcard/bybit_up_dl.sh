#!/bin/sh
# Bybit's network upgrade notices: the page of each (14 KB) says when the upgrade is expected.
cd "$(dirname "$0")/data/bybit" && mkdir -p up; grep -iE "network upgrade|hard fork|mainnet upgrade|upgrade" maintenance_updates.tsv | grep -viE "system upgrade|platform|trading system|server|UTA|unified" | sort -t"$(printf '\t')" -k2 -r | awk -F'\t' '{print $2"\t"$6"\t"$8}' > up.tsv; wc -l < up.tsv
while IFS="$(printf '\t')" read -r rel title url; do k=$(basename "$url"); f="up/$k.txt"; [ -s "$f" ] && continue
  curl -s -L --compressed -m 40 --retry 4 --retry-delay 15 --retry-all-errors -f -A "paper-research-reader" "$url" > page.tmp || continue
  { printf '%s\t%s\n' "$rel" "$title"; perl -0777 -ne 's/"\},\{"text":"//g; s/","(bold|underline|italic)":true\},\{"text":"//g; s/\\u003c[^>]*?\\u003e//g; s/<[^>]*>/ /g; while(/([^{}]{0,220}UTC)/g){print "$1\n"}' page.tmp | awk '!s[$0]++' | head -8; } > up/part; mv up/part "$f"; sleep 0.7
done < up.tsv; rm -f page.tmp; echo done $(ls up | wc -l)
