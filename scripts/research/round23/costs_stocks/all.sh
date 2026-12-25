#!/bin/sh
# order in which the results were made; every line goes through the queue
for x in prep_ix ix decomp t1:vote t1:three t2 n3 n3b one proof final n10 idxauc idxauc2 us1 usfd auc us2 us3 us4 fin2 ea other port; do ./q.sh "${x%%:*}.py" $(echo "$x" | sed -n "s/.*://p"); done
