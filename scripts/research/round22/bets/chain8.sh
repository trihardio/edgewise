#!/bin/zsh
# waits for the trades file, then runs the TruEV scripts
cd "${0:A:h}"; ./chain2.sh maker_y.py:nov:maker_y_nov truev2.py::truev2; while [ ! -f data/trades_KXTRUEV.parquet ]; do sleep 5; done; ./chain2.sh truev_trades.py::truev_trades
