## DON3 parent p0
design/validation: 1127 tr, 25.1%/9.3% win/BE, +1.651R (2x +1.435), PF 3.257, b5 +1.075 || 1329 tr, 21.5%/19.2% win/BE, +0.116R (2x +0.011), PF 1.154, b5 -0.133
vol gate (ATR% >= 3 x round trip) removes 0.0% of trades
| state | side | design | validation |
|---|---|---|---|
| lab=bull | long | 747 tr, 26.8%/8.0% win/BE, +2.387R (2x +2.100), PF 4.197 | 928 tr, 18.1%/19.7% win/BE, -0.078R (2x -0.168), PF 0.903 |
| lab=mixed | long | 380 tr, 21.8%/17.8% win/BE, +0.205R (2x +0.126), PF 1.292 | 401 tr, 29.4%/18.2% win/BE, +0.565R (2x +0.427), PF 1.876 |
| state | side | design | validation |
|---|---|---|---|
| fast=off | long | 1123 tr, 25.2%/9.3% win/BE, +1.661R (2x +1.444), PF 3.273 | 1327 tr, 21.6%/19.2% win/BE, +0.118R (2x +0.013), PF 1.156 |
| fast=ON | long | 4 tr, 0.0%/100.0% win/BE, -1.021R (2x -1.041), PF 0.0 | 2 tr, 0.0%/100.0% win/BE, -1.012R (2x -1.025), PF 0.0 |
chosen on design: {"reg": {"long": ["bull", "mixed"], "short": []}, "fast": {"long": [0], "short": []}}