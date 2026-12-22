# Written before any strategy return after 2024-03-28 was computed
Main book: 41 rules in `rules.py` (minus trend_lowvol); each January rule weights = `pick(..., "mv")` on earlier years, half pooled over all
markets and half per asset class; equal risk per class; positions times C^-0.5 (500 days, shrink 0.5, refreshed every 5 days); 5-day smoothing;
fill at the next close. Fresh window: 2024-04-01 to 2026-12-21 on 67 markets rebuilt from Yahoo, ECB, FRED proxies.
Also read: plain "mv smooth5", trend only (tsm252, ewmac32), carry60, long only.
