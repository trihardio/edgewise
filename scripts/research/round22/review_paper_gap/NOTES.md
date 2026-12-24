# Review of lab paper_gap: notes
- 24 Dec 17:22. The task said an earlier attempt left work here. The folder did not exist: nothing was inherited, everything below starts from zero.
- vf_build.py, vf_sim.py (own code, written before opening the lab's): 418 events, 2022-26. Average of 128 at the 00:00 open: 17.7% a year, Sharpe 1.61, worst fall 8.9%
  (lab 17.2 / 1.57 / 9.4 at 00:01). Daily correlation with the lab file 0.999. 128 separate pots never evened out: 17.3%, 1.49, 9.8%. All 128 versions made money.
- next: minute fills (vf_min.py), attacks (costs, top events, luck, later fills, marks at the highs), December, venue dates against the public APIs; then Crash Net.
- Written, waiting in the queue: cn_build.py + cn_sim.py (Crash Net from raw 15-minute bars), vf_attack.py. Written, not run: vf_dates.py (venue dates again), vf_luck.py, vf_dec.py. Outputs go to data/*.txt.
- Lab's report.md and vf/ code read only after vf_sim.py agreed; its Crash Net code (crash_avg.py ...) not opened yet.
- 17:43 cn_build.py + cn_sim.py done (own code, before the lab's was opened): average of 384 = 28.8% a year, Sharpe 2.65, worst fall 4.9% (lab 27.4 / 2.64 / 5.2), daily correlation 0.989;
  12 versions 29.2 / 2.60 / 5.4 (lab 26.9 / 2.63 / 6.0). 384 of 384 versions made money. Next: cn_attack.py (+ 1% and 2% through), reconcile the 1.4 points with the lab's code.
- 18:30 vf_dates.py: 344 of 344 venue first days equal the lab's list. stats.txt: green days/weeks/months of both files reproduce; 2025-26 Crash Net pays 6-7% a year, last 12 months 4-5%.
- vf_dec.py stopped on a dropped connection, now retries (data/vf_dec.txt). vf_luck.py runs after it (data/vf_net.txt). Queue waits are 10 to 50 minutes a job.
- 18:36 cn_attack.py first run: 2025-10-10 marked at the lows -53%; without 2021 18.0% a year; best 20 days out 11.9%; 2025-26 6.5%. Found a hole in my own cn_sim.py: missing 15-minute bars left
  empty days that pandas skipped. Fixed (sold at the next printed bar), cn_sim.py and cn_attack.py run again into data/cn_base.txt and data/cn_attack.txt.
- Crash Net first-run numbers to keep: 2x costs 26.4%, market sales 1% worse 15.8%, 1% through 19.1%, 2% through 13.1%. After the gap fix compare with data/cn_attack.txt.
- vf_luck.py (data/vf_luck.txt): real events 17.5% a year, Sharpe 1.61 in the simplified scoring; other coins on the same days median -2.3%, best of 1,000 +6.3%; same coins on other days median -4.5%, best +4.9%. 0 of 1,000 both.
- 18:45 vf_attack.py done (data/vf_attack.txt). Fill at 00:01: 16.9% a year, 1.54, 9.4% (lab 17.2 / 1.57 / 9.4); 00:05 16.6; 01:00 14.7; 2x costs at 00:01 15.0% (lab says 16.6%, measured on the 00:00 fill);
  1% a side 11.3%; without the best 5 events 12.7, best 20 events 7.2; without the coins added from notices 16.3; without 2025 11.3; 2022-24 months t 1.0. Beta zero. Verdict so far HOLDS.
- cn gap fix changed nothing (0 empty days). Queued: cn_attack.py again, cn_gap.py, cn_dec.py (December fresh check), vf_dec.py.
- 18:47 cn_attack.py done again after the gap fix, same numbers (data/cn_attack.txt). Days with 10+ coins: 257, 84% won, all of the profit. Verdict so far HOLDS; fade in 2025-26 and the -53% mark confirmed.
- vf_dec.py failed on a Chinese ticker in the address (now quoted), queued again.
- cn_gap.py: the lab's Crash Net file is, to 1e-9, the mean of the round 20 reviewer's stored 384 versions, so it was no new rebuild; mine is one. Bybit-only coins 0.1-0.5% of coin days (the claim says Binance only: harmless). 3.2 of the 4.1 points of difference in 2021 are 19 May 2021.
- vs_pick.py: my own January pick for Venue Fade 10.6%, 0.76; the average beats it at equal risk by t 1.9 (lab 2.3), loses 2.0 in 2023 and 1.9 in 2024. Crash Net: pick 19.6%, 1.08; average better by t 4.9 (lab 3.4), better every year.
- Left: vf_dec.py and cn_dec.py (December), report.md, StructuredOutput.
- vf_dec.py: December 1-24, 12 entries, average of 128 +1.18% (lab +1.25%), 100 of 128 versions above zero, range -7.3% to +8.8%.
- 18:57 report.md written, both claims HOLD. Finished.
