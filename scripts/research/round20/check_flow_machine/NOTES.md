# Flow Machine: is its tested result inflated by the positioning-file leak? (2026-12-23)

Status: started. Plan: `cover.py` (what the files cover), `run.py base` (reproduce the lab), `run.py mask` and `run.py drop` (repairs).

- The machine (`round19/flowbook/a10_blind.py` + `a17_chain.py`) ranks facts inside the top 100 only, and a missing fact counts as 0 (neutral).
- Files hold the months a coin was a member of `perp_members_100.json` plus the month before it entered. Membership of month M is ranked
  on the 30 days before M, so it is known when M starts. What leaks: a value on a day when the coin was not a member that month.
