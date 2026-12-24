#!/bin/sh
grep -v -e "^All labs" -e "^US labs" -e "^IDX" -e "^Round 22 lead" -e "^ndx_stocks" -e "^paper_gap" data/$1.txt | cut -c1-${2:-400}
