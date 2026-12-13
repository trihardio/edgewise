## ICT parent p0
design/validation: 43847 tr, 47.6%/52.8% win/BE, -0.098R (2x -0.208), PF 0.813, b5 -0.117 || 78205 tr, 46.8%/54.3% win/BE, -0.142R (2x -0.280), PF 0.741, b5 -0.155
vol gate (ATR% >= 3 x round trip) removes 10.8% of trades
| state | side | design | validation |
|---|---|---|---|
| lab=bear | long | 10432 tr, 45.8%/54.3% win/BE, -0.162R (2x -0.279), PF 0.711 | 11381 tr, 45.8%/54.2% win/BE, -0.163R (2x -0.312), PF 0.712 |
| lab=bear | short | 11575 tr, 48.9%/52.1% win/BE, -0.061R (2x -0.180), PF 0.88 | 10822 tr, 46.9%/55.5% win/BE, -0.159R (2x -0.306), PF 0.708 |
| lab=bull | long | 8308 tr, 49.0%/52.5% win/BE, -0.068R (2x -0.173), PF 0.867 | 23153 tr, 43.4%/54.5% win/BE, -0.211R (2x -0.342), PF 0.64 |
| lab=bull | short | 8043 tr, 47.3%/52.0% win/BE, -0.090R (2x -0.191), PF 0.827 | 22406 tr, 50.6%/53.6% win/BE, -0.057R (2x -0.197), PF 0.888 |
| lab=mixed | long | 2710 tr, 44.8%/54.0% win/BE, -0.172R (2x -0.269), PF 0.689 | 5292 tr, 48.9%/54.0% win/BE, -0.095R (2x -0.222), PF 0.815 |
| lab=mixed | short | 2779 tr, 48.4%/51.4% win/BE, -0.058R (2x -0.155), PF 0.887 | 5151 tr, 45.8%/54.8% win/BE, -0.167R (2x -0.299), PF 0.696 |
| state | side | design | validation |
|---|---|---|---|
| fast=off | long | 17062 tr, 47.0%/53.6% win/BE, -0.126R (2x -0.240), PF 0.768 | 37337 tr, 44.6%/54.4% win/BE, -0.186R (2x -0.323), PF 0.676 |
| fast=off | short | 17455 tr, 48.9%/52.0% win/BE, -0.060R (2x -0.176), PF 0.882 | 36010 tr, 49.0%/54.3% win/BE, -0.100R (2x -0.243), PF 0.809 |
| fast=ON | long | 4388 tr, 46.5%/53.5% win/BE, -0.129R (2x -0.223), PF 0.757 | 2489 tr, 48.1%/54.3% win/BE, -0.116R (2x -0.236), PF 0.779 |
| fast=ON | short | 4942 tr, 46.2%/52.0% win/BE, -0.109R (2x -0.200), PF 0.793 | 2369 tr, 47.9%/53.7% win/BE, -0.106R (2x -0.221), PF 0.792 |
| state | side | design | validation |
|---|---|---|---|
| hour=00-06 | long | 5138 tr, 47.8%/53.7% win/BE, -0.113R (2x -0.232), PF 0.79 | 10013 tr, 45.8%/54.3% win/BE, -0.162R (2x -0.294), PF 0.709 |
| hour=00-06 | short | 5280 tr, 46.9%/52.7% win/BE, -0.114R (2x -0.229), PF 0.79 | 8864 tr, 49.1%/54.3% win/BE, -0.101R (2x -0.248), PF 0.81 |
| hour=06-12 | long | 5705 tr, 45.6%/54.0% win/BE, -0.157R (2x -0.262), PF 0.713 | 9621 tr, 45.1%/54.4% win/BE, -0.178R (2x -0.316), PF 0.687 |
| hour=06-12 | short | 5576 tr, 48.2%/51.6% win/BE, -0.066R (2x -0.179), PF 0.87 | 9011 tr, 50.5%/54.5% win/BE, -0.076R (2x -0.218), PF 0.852 |
| hour=12-18 | long | 6359 tr, 47.1%/53.1% win/BE, -0.114R (2x -0.223), PF 0.788 | 12143 tr, 43.0%/54.7% win/BE, -0.223R (2x -0.366), PF 0.627 |
| hour=12-18 | short | 6847 tr, 50.6%/51.7% win/BE, -0.021R (2x -0.126), PF 0.958 | 12549 tr, 47.9%/54.4% win/BE, -0.122R (2x -0.255), PF 0.771 |
| hour=18-24 | long | 4248 tr, 47.2%/53.6% win/BE, -0.122R (2x -0.230), PF 0.774 | 8049 tr, 46.1%/53.9% win/BE, -0.149R (2x -0.274), PF 0.73 |
| hour=18-24 | short | 4694 tr, 46.7%/52.2% win/BE, -0.103R (2x -0.211), PF 0.802 | 7955 tr, 48.6%/53.7% win/BE, -0.095R (2x -0.240), PF 0.816 |
chosen on design: {"reg": {"long": [], "short": []}, "fast": {"long": [], "short": []}, "tod": {"long": [], "short": []}}