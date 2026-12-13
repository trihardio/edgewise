## SQZ parent p0
design/validation: 744 tr, 35.1%/12.1% win/BE, +1.619R (2x +1.479), PF 3.94, b5 +1.042 || 906 tr, 29.1%/25.3% win/BE, +0.119R (2x +0.043), PF 1.213, b5 -0.122
vol gate (ATR% >= 3 x round trip) removes 0.0% of trades
| state | side | design | validation |
|---|---|---|---|
| lab=bull | long | 555 tr, 38.6%/10.9% win/BE, +2.141R (2x +1.977), PF 5.144 | 636 tr, 24.4%/25.3% win/BE, -0.029R (2x -0.110), PF 0.952 |
| lab=mixed | long | 189 tr, 24.9%/22.6% win/BE, +0.088R (2x +0.016), PF 1.135 | 270 tr, 40.4%/24.6% win/BE, +0.468R (2x +0.402), PF 2.073 |
| state | side | design | validation |
|---|---|---|---|
| fast=off | long | 742 tr, 35.2%/12.1% win/BE, +1.626R (2x +1.486), PF 3.959 | 903 tr, 29.2%/25.3% win/BE, +0.122R (2x +0.046), PF 1.22 |
| fast=ON | long | 2 tr, 0.0%/100.0% win/BE, -1.008R (2x -1.017), PF 0.0 | 3 tr, 0.0%/100.0% win/BE, -1.028R (2x -1.058), PF 0.0 |
chosen on design: {"reg": {"long": ["bull", "mixed"], "short": []}, "fast": {"long": [0], "short": []}}