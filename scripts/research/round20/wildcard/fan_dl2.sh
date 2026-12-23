#!/bin/sh
# Never-used names for a fresh check: fan tokens on Gate (hourly archive), their matches, and the F1 calendar for ALPINE.
cd "$(dirname "$0")/data" && mkdir -p gate espn2 f1
A="User-Agent: paper-research-reader"
for y in 2022 2023 2024 2025 2026; do [ -s f1/$y.tsv ] || curl -s -m 60 --retry 4 -H "$A" "https://api.jolpi.ca/ergast/f1/$y.json" | jq -r '.MRData.RaceTable.Races[]|[.date,.time,.raceName,(.Sprint.date//""),(.Sprint.time//""),(.Qualifying.date//""),(.Qualifying.time//"")]|@tsv' > f1/$y.tsv; sleep 0.5; done
for t in AFC:359 INTER:110 SPURS:367 ARG:202 POR:482 NAP:114 TRA:997 AVL:362 FB:436; do
  for y in 2022 2023 2024 2025 2026; do f=espn2/${t%%:*}_$y.tsv; [ -s $f ] && continue
    curl -s -L --compressed -m 60 --retry 4 -H "$A" "https://site.api.espn.com/apis/site/v2/sports/soccer/all/teams/${t##*:}/schedule?season=$y" |
      jq -r --arg id "${t##*:}" '.events[]? | .competitions[0] as $c | ($c.competitors[]|select(.id==$id)) as $a | ($c.competitors[]|select(.id!=$id)) as $b | [.id,.date,.season.displayName,(.league.abbreviation//""),$a.homeAway,($a.score.value//-1),($b.score.value//-1),($a.team.displayName+" v "+$b.team.displayName),($c.status.type.name)] | @tsv' > $f; sleep 0.3
  done
done
head -1 -q espn2/*_2024.tsv | cut -f8
for t in AFC INTER SPURS ARG POR NAP TRA AVL FB; do f=gate/$t.csv; [ -s $f ] && continue; : > $f.part
  for y in 2022 2023 2024 2025 2026; do for m in 01 02 03 04 05 06 07 08 09 10 11 12; do
    curl -s -f -L -m 40 --retry 2 -H "$A" "https://download.gatedata.org/spot/candlesticks_1h/$y$m/${t}_USDT-$y$m.csv.gz" -o gate/k.gz && gunzip -c gate/k.gz >> $f.part; done; done
  mv $f.part $f; echo $t $(wc -l < $f); done
