#!/bin/sh
# show.sh <csv> : the green columns of a result table, short
sed 's/"\([^"]*\),\([^"]*\)"/\1;\2/g' "$1" | awk -F, 'NR==1{for(i=1;i<=NF;i++)h[$i]=i; next}{t=h["tag"]?$h["tag"]:$h["pool"]" "$h["how"]" "$h["top"]" "$h["pm"]; printf "%-27s n%4.1f yr%5.1f sr%5.2f dd%5.1f d%5.1f w%5.1f m%5.1f wd%5.1f wm%5.1f\n",t,$h["n"],$h["yr"],$h["sr"],$h["dd"],$h["day"],$h["week"],$h["month"],$h["wd"],$h["wm"]}'
