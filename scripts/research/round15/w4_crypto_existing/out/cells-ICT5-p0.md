## ICT5 parent p0
design/validation: 7996 tr, 47.6%/54.4% win/BE, -0.137R (2x -0.314), PF 0.763, b5 -0.175 || 14586 tr, 44.5%/56.8% win/BE, -0.247R (2x -0.470), PF 0.611, b5 -0.272
vol gate (ATR% >= 3 x round trip) removes 12.6% of trades
| state | side | design | validation |
|---|---|---|---|
| lab=bear | long | 1624 tr, 47.8%/55.8% win/BE, -0.158R (2x -0.329), PF 0.727 | 1791 tr, 43.7%/55.8% win/BE, -0.250R (2x -0.473), PF 0.613 |
| lab=bear | short | 2288 tr, 47.5%/54.4% win/BE, -0.143R (2x -0.360), PF 0.757 | 2229 tr, 44.5%/58.3% win/BE, -0.274R (2x -0.516), PF 0.574 |
| lab=bull | long | 1519 tr, 47.7%/53.2% win/BE, -0.113R (2x -0.263), PF 0.8 | 3796 tr, 41.9%/56.1% win/BE, -0.284R (2x -0.469), PF 0.563 |
| lab=bull | short | 1513 tr, 46.1%/55.2% win/BE, -0.180R (2x -0.360), PF 0.695 | 4814 tr, 46.8%/57.0% win/BE, -0.208R (2x -0.449), PF 0.664 |
| lab=mixed | long | 337 tr, 44.8%/55.7% win/BE, -0.212R (2x -0.341), PF 0.645 | 827 tr, 46.1%/56.8% win/BE, -0.213R (2x -0.419), PF 0.649 |
| lab=mixed | short | 715 tr, 52.2%/51.8% win/BE, +0.008R (2x -0.132), PF 1.016 | 1129 tr, 44.4%/57.2% win/BE, -0.259R (2x -0.505), PF 0.596 |
| state | side | design | validation |
|---|---|---|---|
| fast=off | long | 2951 tr, 48.5%/54.5% win/BE, -0.121R (2x -0.287), PF 0.785 | 6077 tr, 43.0%/56.1% win/BE, -0.262R (2x -0.460), PF 0.591 |
| fast=off | short | 3292 tr, 48.3%/55.0% win/BE, -0.136R (2x -0.346), PF 0.764 | 7529 tr, 45.9%/57.3% win/BE, -0.231R (2x -0.478), PF 0.633 |
| fast=ON | long | 529 tr, 41.8%/55.6% win/BE, -0.268R (2x -0.380), PF 0.574 | 337 tr, 40.4%/56.0% win/BE, -0.324R (2x -0.536), PF 0.531 |
| fast=ON | short | 1224 tr, 46.3%/52.1% win/BE, -0.119R (2x -0.264), PF 0.794 | 643 tr, 44.5%/57.7% win/BE, -0.255R (2x -0.440), PF 0.587 |
| state | side | design | validation |
|---|---|---|---|
| hour=00-06 | long | 268 tr, 50.4%/53.2% win/BE, -0.060R (2x -0.269), PF 0.893 | 521 tr, 42.4%/58.1% win/BE, -0.316R (2x -0.531), PF 0.531 |
| hour=00-06 | short | 417 tr, 44.6%/54.2% win/BE, -0.208R (2x -0.469), PF 0.681 | 729 tr, 45.0%/58.1% win/BE, -0.275R (2x -0.589), PF 0.59 |
| hour=06-12 | long | 1739 tr, 48.1%/54.4% win/BE, -0.123R (2x -0.265), PF 0.779 | 3076 tr, 43.4%/56.3% win/BE, -0.258R (2x -0.451), PF 0.594 |
| hour=06-12 | short | 2095 tr, 47.8%/54.8% win/BE, -0.141R (2x -0.329), PF 0.753 | 3718 tr, 46.4%/56.8% win/BE, -0.211R (2x -0.434), PF 0.658 |
| hour=12-18 | long | 1252 tr, 46.1%/55.3% win/BE, -0.184R (2x -0.347), PF 0.69 | 2377 tr, 41.8%/55.3% win/BE, -0.276R (2x -0.480), PF 0.58 |
| hour=12-18 | short | 1661 tr, 49.6%/53.0% win/BE, -0.070R (2x -0.234), PF 0.873 | 2993 tr, 45.5%/57.1% win/BE, -0.233R (2x -0.457), PF 0.627 |
| hour=18-24 | long | 221 tr, 46.6%/55.0% win/BE, -0.175R (2x -0.361), PF 0.715 | 440 tr, 45.9%/56.4% win/BE, -0.207R (2x -0.385), PF 0.657 |
| hour=18-24 | short | 343 tr, 42.6%/56.2% win/BE, -0.283R (2x -0.552), PF 0.577 | 732 tr, 45.1%/60.1% win/BE, -0.304R (2x -0.638), PF 0.544 |
chosen on design: {"reg": {"long": [], "short": ["mixed"]}, "fast": {"long": [], "short": []}, "tod": {"long": [], "short": []}}