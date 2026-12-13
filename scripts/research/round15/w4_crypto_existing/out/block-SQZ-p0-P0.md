### Q0 Squeeze parent  (SQZ p0 P0)

- design: 744 tr, 35.1%/12.1% win/BE, +1.619R (2x +1.479), PF 3.94, b5 +1.042
- validation: 906 tr, 29.1%/25.3% win/BE, +0.119R (2x +0.043), PF 1.213, b5 -0.122; ex best 3 coins + 10 days -0.2899
- controls design: rand {'mean': 0.6828, 'max': 0.7233, 'n': 3}, shift {'mean': 1.1981, 'max': 1.2736, 'n': 3}
- controls validation: rand {'mean': -0.0427, 'max': -0.0281, 'n': 3}, shift {'mean': 0.0052, 'max': 0.0384, 'n': 3}
- per year (trades, mean R): 2019: 96, -0.278; 2020: 360, +1.066; 2021: 288, +2.944; 2023: 311, +0.333; 2024: 304, +0.121; 2025: 199, -0.228; 2026: 92, +0.137
- by shared label: bull: D 555 tr, 38.6%/10.9% win/BE, +2.141R (2x +1.977), PF 5.144 / V 636 tr, 24.4%/25.3% win/BE, -0.029R (2x -0.110), PF 0.952 || mixed: D 189 tr, 24.9%/22.6% win/BE, +0.088R (2x +0.016), PF 1.135 / V 270 tr, 40.4%/24.6% win/BE, +0.468R (2x +0.402), PF 2.073
- by fast-bear: 0: D 742 tr, 35.2%/12.1% win/BE, +1.626R (2x +1.486), PF 3.959 / V 903 tr, 29.2%/25.3% win/BE, +0.122R (2x +0.046), PF 1.22 || 1: D 2 tr, 0.0%/100.0% win/BE, -1.008R (2x -1.017), PF 0.0 / V 3 tr, 0.0%/100.0% win/BE, -1.028R (2x -1.058), PF 0.0
- pass items: ok D: n>=30 (or 20 days), ok D: mean>0, b5>0, ok D: PF>=1.2, ok D: 2x>0, ok D: beats rand+shift, ok V: n>=30 (or 20 days), ok V: mean>0, ok V: 2x>0, ok V: PF>=1.1, NO V: ex best 3 coins+10 days>0, ok V: beats rand, ok V: >=3 years positive (years with 10+ trades) => no pass
- demo 100,000 (final %, max DD %, taken/skipped): P 1.0% 1x: +1509.0% [+1509,+1509] dd -78.9 (1650/0); P 1.0% 2x: +508.0% [+508,+508] dd -82.7 (1650/0); L 1.0% 1x: +69.7% [+54,+150] dd -29.8 (274/1376); L 1.0% 2x: +76.3% [+44,+128] dd -38.6 (266/1384); P 0.25% 1x: +490.8% [+491,+491] dd -28.2 (1650/0); P 0.25% 2x: +332.3% [+332,+332] dd -31.4 (1650/0); L 0.25% 1x: +183.5% [+170,+203] dd -13.4 (807/843); L 0.25% 2x: +142.0% [+123,+147] dd -14.1 (809/841)