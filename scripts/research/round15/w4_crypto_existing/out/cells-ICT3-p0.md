## ICT3 parent p0
design/validation: 50476 tr, 28.9%/33.5% win/BE, -0.150R (2x -0.360), PF 0.809, b5 -0.177 || 90122 tr, 27.7%/34.8% win/BE, -0.231R (2x -0.503), PF 0.72, b5 -0.250
vol gate (ATR% >= 3 x round trip) removes 11.2% of trades
| state | side | design | validation |
|---|---|---|---|
| lab=bear | long | 12185 tr, 26.4%/33.6% win/BE, -0.242R (2x -0.470), PF 0.709 | 12986 tr, 27.2%/33.9% win/BE, -0.230R (2x -0.515), PF 0.727 |
| lab=bear | short | 13195 tr, 31.3%/34.4% win/BE, -0.101R (2x -0.331), PF 0.867 | 12379 tr, 28.2%/36.8% win/BE, -0.268R (2x -0.554), PF 0.676 |
| lab=bull | long | 9547 tr, 29.1%/32.7% win/BE, -0.122R (2x -0.323), PF 0.843 | 26665 tr, 24.5%/34.4% win/BE, -0.329R (2x -0.581), PF 0.619 |
| lab=bull | short | 9225 tr, 29.3%/33.1% win/BE, -0.126R (2x -0.322), PF 0.836 | 26034 tr, 30.8%/34.6% win/BE, -0.127R (2x -0.411), PF 0.841 |
| lab=mixed | long | 3078 tr, 26.2%/32.9% win/BE, -0.223R (2x -0.396), PF 0.723 | 6130 tr, 28.4%/33.7% win/BE, -0.177R (2x -0.416), PF 0.778 |
| lab=mixed | short | 3246 tr, 30.2%/32.7% win/BE, -0.082R (2x -0.256), PF 0.891 | 5928 tr, 28.0%/35.5% win/BE, -0.238R (2x -0.512), PF 0.707 |
| state | side | design | validation |
|---|---|---|---|
| fast=off | long | 19709 tr, 27.7%/33.2% win/BE, -0.185R (2x -0.401), PF 0.771 | 42964 tr, 25.6%/34.2% win/BE, -0.288R (2x -0.552), PF 0.662 |
| fast=off | short | 19995 tr, 30.6%/33.8% win/BE, -0.106R (2x -0.327), PF 0.862 | 41700 tr, 29.7%/35.3% win/BE, -0.181R (2x -0.469), PF 0.776 |
| fast=ON | long | 5101 tr, 26.4%/33.3% win/BE, -0.227R (2x -0.419), PF 0.72 | 2817 tr, 28.5%/33.4% win/BE, -0.161R (2x -0.355), PF 0.795 |
| fast=ON | short | 5671 tr, 29.8%/33.4% win/BE, -0.115R (2x -0.288), PF 0.847 | 2641 tr, 29.6%/35.5% win/BE, -0.180R (2x -0.384), PF 0.766 |
| state | side | design | validation |
|---|---|---|---|
| hour=00-06 | long | 5984 tr, 27.0%/32.8% win/BE, -0.199R (2x -0.403), PF 0.756 | 11583 tr, 26.4%/34.6% win/BE, -0.274R (2x -0.550), PF 0.677 |
| hour=00-06 | short | 6055 tr, 29.3%/34.0% win/BE, -0.154R (2x -0.375), PF 0.804 | 10292 tr, 29.2%/35.1% win/BE, -0.195R (2x -0.488), PF 0.762 |
| hour=06-12 | long | 6603 tr, 25.6%/33.2% win/BE, -0.256R (2x -0.474), PF 0.692 | 11187 tr, 24.7%/33.7% win/BE, -0.312R (2x -0.594), PF 0.644 |
| hour=06-12 | short | 6360 tr, 30.6%/32.7% win/BE, -0.072R (2x -0.289), PF 0.905 | 10494 tr, 30.4%/34.3% win/BE, -0.133R (2x -0.434), PF 0.835 |
| hour=12-18 | long | 7320 tr, 29.6%/33.7% win/BE, -0.131R (2x -0.328), PF 0.829 | 13893 tr, 25.7%/34.4% win/BE, -0.282R (2x -0.526), PF 0.66 |
| hour=12-18 | short | 7895 tr, 33.5%/33.9% win/BE, -0.014R (2x -0.206), PF 0.98 | 14564 tr, 30.0%/35.8% win/BE, -0.180R (2x -0.422), PF 0.77 |
| hour=18-24 | long | 4903 tr, 27.2%/32.9% win/BE, -0.195R (2x -0.426), PF 0.763 | 9118 tr, 26.5%/33.8% win/BE, -0.247R (2x -0.484), PF 0.706 |
| hour=18-24 | short | 5356 tr, 26.9%/34.2% win/BE, -0.236R (2x -0.452), PF 0.708 | 8991 tr, 29.1%/35.9% win/BE, -0.222R (2x -0.539), PF 0.732 |
chosen on design: {"reg": {"long": [], "short": []}, "fast": {"long": [], "short": []}, "tod": {"long": [], "short": []}}