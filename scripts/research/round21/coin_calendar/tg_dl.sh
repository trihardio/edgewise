#!/bin/sh
# Public preview pages of a Telegram channel, newest to oldest, one request at a time. usage: tg_dl.sh <channel> <first before-id> <stop id>
# t.me has no robots.txt (404 on 2026-12-24). Every page is kept gzipped in data/tg/<channel>/<before>.html.gz; a page on disk is not fetched again.
cd "$(dirname "$0")"; d=data/tg/$1; mkdir -p "$d"; b=$2; bad=0
while [ "$b" -gt "$3" ]; do
  f=$d/$b.html.gz
  if [ ! -s "$f" ]; then
    curl -s -m 30 --compressed -A paper-research-reader "https://t.me/s/$1?before=$b" -o "$d/tmp.html"
    if grep -q data-post "$d/tmp.html"; then gzip -c "$d/tmp.html" > "$d/tmp.gz" && mv "$d/tmp.gz" "$f"; bad=0
    else bad=$((bad+1)); echo "bad $b $bad"; sleep $((bad*20)); [ $bad -ge 6 ] && exit 1; [ $bad -ge 3 ] && b=$((b-20)); continue; fi
    sleep 0.7
  fi
  n=$(gzip -dc "$f" | grep -oE 'data-post="[^"]*/[0-9]+"' | grep -oE '[0-9]+"$' | tr -d '"' | sort -n | head -1)
  if [ -n "$n" ] && [ "$n" -lt "$b" ]; then b=$n; else b=$((b-20)); fi
done; echo done "$1"
