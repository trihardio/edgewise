#!/bin/sh
# after the download: grid first, then the tests side by side in the queue
cd "$(dirname "$0")"; until grep -q done data/ss_log.txt; do sleep 5; done
./q.sh queue_build.py > out_queue_build.txt 2>&1
./q.sh avg.py new mix > out_avg.txt 2>&1 &
./q.sh avg.py lab old > out_avg2.txt 2>&1 &
./q.sh queue2.py mix facts > out_queue_facts.txt 2>&1 &
./q.sh queue2.py mix fills > out_queue_fills.txt 2>&1 &
./q.sh queue2.py mix clock > out_queue_clock.txt 2>&1 &
./q.sh queue2.py mix rank > out_queue_rank.txt 2>&1 &
wait
