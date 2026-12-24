#!/bin/zsh
# state of every running log, one line each
cd "${0:A:h}"; date; for f in *.log; do printf '%s: ' $f; grep -v 'labs\|lead,\|ndx_s\|paper_gap' $f | tail -1 | cut -c1-140; done
