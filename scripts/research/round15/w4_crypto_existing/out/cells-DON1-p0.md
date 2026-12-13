## DON1 parent p0
design/validation: 904 tr, 42.9%/13.4% win/BE, +1.608R (2x +1.465), PF 4.845, b5 +1.245 || 1564 tr, 27.5%/27.3% win/BE, +0.006R (2x -0.056), PF 1.011, b5 -0.131
vol gate (ATR% >= 3 x round trip) removes 0.0% of trades
| state | side | design | validation |
|---|---|---|---|
| lab=bear | long | 160 tr, 58.1%/16.3% win/BE, +1.439R (2x +1.336), PF 7.114 | 430 tr, 24.2%/32.4% win/BE, -0.185R (2x -0.216), PF 0.667 |
| lab=bull | long | 595 tr, 41.3%/11.3% win/BE, +2.023R (2x +1.849), PF 5.524 | 808 tr, 25.4%/26.1% win/BE, -0.019R (2x -0.093), PF 0.964 |
| lab=mixed | long | 146 tr, 32.2%/27.6% win/BE, +0.122R (2x +0.056), PF 1.243 | 326 tr, 37.1%/25.9% win/BE, +0.319R (2x +0.248), PF 1.691 |
| lab=none | long | 3 tr, 66.7%/38.5% win/BE, +0.749R (2x +0.699), PF 3.19 | 0 trades |
| state | side | design | validation |
|---|---|---|---|
| fast=off | long | 878 tr, 43.3%/13.3% win/BE, +1.663R (2x +1.517), PF 4.985 | 1520 tr, 27.8%/27.3% win/BE, +0.015R (2x -0.047), PF 1.029 |
| fast=ON | long | 26 tr, 30.8%/50.6% win/BE, -0.253R (2x -0.294), PF 0.435 | 44 tr, 15.9%/32.3% win/BE, -0.333R (2x -0.350), PF 0.397 |
chosen on design: {"reg": {"long": ["bear", "bull", "mixed"], "short": []}, "fast": {"long": [0], "short": []}}