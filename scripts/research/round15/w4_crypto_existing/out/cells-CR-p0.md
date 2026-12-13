## CR parent p0
design/validation: 372 tr, 58.3%/50.6% win/BE, +0.121R (2x +0.097), PF 1.37, b5 -0.135 || 587 tr, 68.3%/41.9% win/BE, +0.405R (2x +0.379), PF 2.994, b5 +0.224
vol gate (ATR% >= 3 x round trip) removes 0.0% of trades
| state | side | design | validation |
|---|---|---|---|
| lab=bear | long | 90 tr, 66.7%/50.0% win/BE, +0.306R (2x +0.282), PF 2.001 | 233 tr, 68.7%/45.8% win/BE, +0.407R (2x +0.373), PF 2.598 |
| lab=bull | long | 171 tr, 40.4%/48.3% win/BE, -0.134R (2x -0.162), PF 0.723 | 236 tr, 63.6%/38.2% win/BE, +0.313R (2x +0.293), PF 2.822 |
| lab=mixed | long | 108 tr, 80.6%/42.4% win/BE, +0.385R (2x +0.368), PF 5.635 | 118 tr, 77.1%/42.4% win/BE, +0.584R (2x +0.560), PF 4.574 |
| lab=none | long | 3 tr, 33.3%/55.7% win/BE, -0.409R (2x -0.429), PF 0.398 | 0 trades |
| state | side | design | validation |
|---|---|---|---|
| fast=off | long | 181 tr, 57.5%/48.0% win/BE, +0.179R (2x +0.153), PF 1.465 | 359 tr, 63.0%/41.9% win/BE, +0.293R (2x +0.269), PF 2.355 |
| fast=ON | long | 191 tr, 59.2%/53.9% win/BE, +0.065R (2x +0.044), PF 1.241 | 228 tr, 76.8%/44.1% win/BE, +0.580R (2x +0.551), PF 4.191 |
chosen on design: {"reg": {"long": ["bear", "mixed"], "short": []}, "fast": {"long": [0, 1], "short": []}}