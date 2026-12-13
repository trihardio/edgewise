### E0 Donchian v3 parent  (DON3 p0 P0)

- design: 1127 tr, 25.1%/9.3% win/BE, +1.651R (2x +1.481), PF 3.257, b5 +1.075
- validation: 1329 tr, 21.5%/19.2% win/BE, +0.116R (2x +0.011), PF 1.154, b5 -0.133; ex best 3 coins + 10 days -0.2696
- controls design: rand {'mean': 1.4278, 'max': 1.573, 'n': 3}, shift {'mean': 1.7895, 'max': 1.9387, 'n': 3}
- controls validation: rand {'mean': -0.0376, 'max': -0.0145, 'n': 3}, shift {'mean': -0.0438, 'max': -0.0309, 'n': 3}
- per year (trades, mean R): 2019: 79, -0.283; 2020: 477, +1.942; 2021: 571, +1.676; 2023: 477, +0.328; 2024: 466, +0.203; 2025: 251, -0.479; 2026: 135, +0.172
- by shared label: bull: D 747 tr, 26.8%/8.0% win/BE, +2.387R (2x +2.168), PF 4.197 / V 928 tr, 18.1%/19.7% win/BE, -0.078R (2x -0.166), PF 0.903 || mixed: D 380 tr, 21.8%/17.8% win/BE, +0.205R (2x +0.126), PF 1.292 / V 401 tr, 29.4%/18.2% win/BE, +0.565R (2x +0.416), PF 1.876
- by fast-bear: 0: D 1123 tr, 25.2%/9.3% win/BE, +1.661R (2x +1.490), PF 3.273 / V 1327 tr, 21.6%/19.2% win/BE, +0.118R (2x +0.012), PF 1.156 || 1: D 4 tr, 0.0%/100.0% win/BE, -1.021R (2x -1.041), PF 0.0 / V 2 tr, 0.0%/100.0% win/BE, -1.012R (2x -1.025), PF 0.0
- pass items: ok D: n>=30 (or 20 days), ok D: mean>0, b5>0, ok D: PF>=1.2, ok D: 2x>0, NO D: beats rand+shift, ok V: n>=30 (or 20 days), ok V: mean>0, ok V: 2x>0, ok V: PF>=1.1, NO V: ex best 3 coins+10 days>0, ok V: beats rand, ok V: >=3 years positive (years with 10+ trades) => no pass
- demo 100,000 (final %, max DD %, taken/skipped): P 1.0% 1x: +892.8% [+893,+893] dd -90.1 (2456/0); P 1.0% 2x: +114.6% [+115,+115] dd -93.0 (2464/0); L 1.0% 1x: +437.4% [+166,+871] dd -44.1 (411/2045); L 1.0% 2x: +374.0% [+184,+1257] dd -48.1 (412/2052); P 0.25% 1x: +676.5% [+676,+676] dd -42.2 (2456/0); P 0.25% 2x: +361.0% [+361,+361] dd -48.9 (2464/0); L 0.25% 1x: +609.9% [+530,+699] dd -19.8 (1155/1301); L 0.25% 2x: +397.0% [+328,+471] dd -22.2 (1159/1305)