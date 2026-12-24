#!/bin/sh
D="$(dirname "$0")"; cd "$D"
for s in "$@"; do ./run.sh $s; done
