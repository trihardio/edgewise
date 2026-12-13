## ICT4 parent p0
design/validation: 57873 tr, 46.2%/55.0% win/BE, -0.181R (2x -0.389), PF 0.701, b5 -0.199 || 103559 tr, 44.6%/56.9% win/BE, -0.253R (2x -0.523), PF 0.609, b5 -0.266
vol gate (ATR% >= 3 x round trip) removes 11.3% of trades
| state | side | design | validation |
|---|---|---|---|
| lab=bear | long | 13987 tr, 44.8%/56.8% win/BE, -0.240R (2x -0.467), PF 0.619 | 15110 tr, 43.7%/56.7% win/BE, -0.271R (2x -0.558), PF 0.591 |
| lab=bear | short | 15086 tr, 46.5%/54.5% win/BE, -0.165R (2x -0.392), PF 0.727 | 14314 tr, 44.6%/58.2% win/BE, -0.274R (2x -0.554), PF 0.578 |
| lab=bull | long | 10957 tr, 46.9%/54.7% win/BE, -0.160R (2x -0.346), PF 0.73 | 30660 tr, 42.2%/57.4% win/BE, -0.308R (2x -0.555), PF 0.542 |
| lab=bull | short | 10665 tr, 46.6%/54.2% win/BE, -0.156R (2x -0.355), PF 0.737 | 29726 tr, 47.4%/56.1% win/BE, -0.182R (2x -0.467), PF 0.704 |
| lab=mixed | long | 3498 tr, 43.7%/55.0% win/BE, -0.228R (2x -0.402), PF 0.635 | 6985 tr, 45.2%/56.2% win/BE, -0.223R (2x -0.474), PF 0.642 |
| lab=mixed | short | 3680 tr, 48.7%/54.3% win/BE, -0.114R (2x -0.299), PF 0.799 | 6764 tr, 44.9%/57.7% win/BE, -0.254R (2x -0.521), PF 0.598 |
| state | side | design | validation |
|---|---|---|---|
| fast=off | long | 22631 tr, 45.5%/55.8% win/BE, -0.208R (2x -0.415), PF 0.663 | 49529 tr, 42.8%/57.2% win/BE, -0.292R (2x -0.555), PF 0.562 |
| fast=off | short | 22967 tr, 47.2%/54.6% win/BE, -0.154R (2x -0.377), PF 0.742 | 47780 tr, 46.3%/57.0% win/BE, -0.219R (2x -0.506), PF 0.652 |
| fast=ON | long | 5811 tr, 45.3%/55.6% win/BE, -0.207R (2x -0.400), PF 0.662 | 3226 tr, 45.6%/55.1% win/BE, -0.191R (2x -0.389), PF 0.684 |
| fast=ON | short | 6464 tr, 45.6%/53.5% win/BE, -0.162R (2x -0.334), PF 0.728 | 3024 tr, 45.7%/55.5% win/BE, -0.196R (2x -0.390), PF 0.673 |
| state | side | design | validation |
|---|---|---|---|
| hour=00-06 | long | 6905 tr, 46.4%/55.9% win/BE, -0.194R (2x -0.402), PF 0.683 | 13323 tr, 43.6%/57.4% win/BE, -0.281R (2x -0.556), PF 0.574 |
| hour=00-06 | short | 6891 tr, 45.0%/55.0% win/BE, -0.206R (2x -0.434), PF 0.67 | 11784 tr, 45.9%/57.1% win/BE, -0.231R (2x -0.520), PF 0.639 |
| hour=06-12 | long | 7516 tr, 44.0%/56.5% win/BE, -0.251R (2x -0.469), PF 0.605 | 12893 tr, 42.1%/57.6% win/BE, -0.318R (2x -0.601), PF 0.536 |
| hour=06-12 | short | 7352 tr, 47.3%/54.0% win/BE, -0.138R (2x -0.356), PF 0.767 | 12007 tr, 48.2%/57.2% win/BE, -0.188R (2x -0.482), PF 0.694 |
| hour=12-18 | long | 8436 tr, 46.6%/55.2% win/BE, -0.173R (2x -0.360), PF 0.708 | 16019 tr, 42.4%/56.4% win/BE, -0.284R (2x -0.524), PF 0.569 |
| hour=12-18 | short | 9033 tr, 49.7%/53.5% win/BE, -0.077R (2x -0.260), PF 0.861 | 16683 tr, 46.2%/56.2% win/BE, -0.203R (2x -0.443), PF 0.669 |
| hour=18-24 | long | 5585 tr, 44.7%/55.4% win/BE, -0.219R (2x -0.428), PF 0.651 | 10520 tr, 44.4%/56.9% win/BE, -0.256R (2x -0.496), PF 0.604 |
| hour=18-24 | short | 6155 tr, 44.0%/55.6% win/BE, -0.235R (2x -0.463), PF 0.628 | 10330 tr, 44.8%/57.3% win/BE, -0.261R (2x -0.585), PF 0.603 |
chosen on design: {"reg": {"long": [], "short": []}, "fast": {"long": [], "short": []}, "tod": {"long": [], "short": []}}