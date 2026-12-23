# us_fundamentals notes
- 2026-12-23 morning (first agent): `lib.py`, `base.py` (month-end panel from round 19's survivor-free prices -> data/base.npz), `ic.py` (quintile look, 2012-2019 only). Found: net share issuance top fifth trails by 5% a year, mostly in $100-500m caps; its 1.5 GB facts download died at 0.5%.
- 2026-12-23 13:40 (second agent): dropped the 1.5 GB file. New source ZipLime/company-fundamentals `fundamentals_wide` (133 MB, as filed, acceptance time). `get_wide.py` fetches it.
- 22:21 (third agent): all 288 files on disk. facts.py now streams features (data/fac.npz); feat.py = ranked rows, ml.py = walk-forward ridge and trees (gbm.c copied from us_text).
