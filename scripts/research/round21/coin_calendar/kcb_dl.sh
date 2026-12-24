#!/bin/sh
# Text of KuCoin notices about upgrades, swaps, migrations and closed deposits (pages open to scripts per robots.txt), one a second
cd "$(dirname "$0")/data/kc"; mkdir -p body; (grep -iE "network upgrade|hard fork|swap|migrat|rebrand|redenom" want.tsv; grep -viE "network upgrade|hard fork|swap|migrat|rebrand|redenom" want.tsv) | while IFS="$(printf '\t')" read -r t n u; do k=$(printf %s "$u" | md5 -q); [ -s body/$k.txt ] && continue
  curl -s -L -m 30 --compressed -A paper-research-reader "$u" -o t.html && { printf '%s\t%s\t' "$t" "$n"; perl -0ne 'print $1 if /"content":"((?:[^"\\]|\\.)*)"/' t.html | tr '\n' ' '; echo; } > b.tmp && mv b.tmp body/$k.txt; sleep 0.6; done; echo done
