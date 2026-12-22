# Freeze: funding carry book (written 2026-12-21T22:49:19Z, before this rule was run on any bar from 2024-01-01 on)

**Rule (primary):** the docstring of carry_book.py: N 3 days, enter above 0.05% a day, leave below 0, at most 90 days, 20 equal pairs.
**Secondary, for information:** the same with entry above 0.10% a day.
**Design 2020-09 to 2023-12:** +20.6% a year on full capital, drawdown 1.00%, green days 69% (days with a position), trades
won 70% (break-even 7%), 2x costs +17.9%. 2021 made +54.0%, 2022 -0.3%. Versions run before: 24 in carry.py, 6 in carry_book.py.
**Expectation:** much less than design, about +5% a year, because funding has fallen since 2021.
**Pass on 2024-01-01 to 2026-11-26, primary, all five:** trades won at least 65%; green days at least 60%; return above zero
at 2x costs; drawdown at most 5%; no calendar year below -1%.
**Known before:** the Flow Book's read of the same years showed that funding still pays there (+11.7% a year of its return).
Code: carry.py 44ca4097ade48114;carry_book.py 4a281165567c83f6;
