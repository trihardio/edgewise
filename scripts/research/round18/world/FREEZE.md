# Freeze, written before the sealed years (2018-01-02 to 2026-11-30) were downloaded (2026-12-22)

**Finalist 1, "World Trend Tilt" (book C).** 17 ETFs in three blocks of equal risk: equity SPY QQQ IWM EFA EEM EWJ VNQ;
bonds TLT IEF LQD TIP; commodities GLD SLV USO DBA DBB UNG. In a block: inverse 60-day volatility. Each weight is
multiplied by 0.5 + 0.5 x s, where s is the mean sign of the 63-, 126- and 252-day return over T-bills (so 0 to 1, never
short). Weights set on the last close of each month, filled at the next day's close, whole book scaled to 10% trailing
60-day volatility, gross cap 4x. Code: `run3.py book_c` = `run4.py book()`.
**Finalist 2 = finalist 1 plus SPY at 1x of equity from the close before to the close of each scheduled FOMC decision day.**
Costs: 0.05% a side, T-bill + 1.5% on gross above 1x (the FOMC day adds one night of it, ignored).

**Pass (brief, books):** Sharpe over T-bills >= 0.8, positive at 2x costs, at least 6 of 9 years positive (2026 to 30 Nov),
drawdown <= 25%, positive without the best 10 days. Design t 2.99 and 3.42 against best-of-44 luck of about 2.2.
**Also reported, never promoted:** book B (no signal), trend long-short 3-6-12, the C - B gap, 200 shifted-signal books,
the VIX cut on C, overnight SPY, turn of the month SPY, FOMC day alone; 10% and 15% volatility and a 2x gross cap;
correlation with the Flow Book and IHSG. One run. No change after it.
