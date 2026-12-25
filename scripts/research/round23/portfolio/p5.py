"""Step 5: the US Desk's smallest commissions by account size: 35 cents an order against the 5 bps of the traded value that the simulator charges for commission."""
from base23 import *
u = USE["2022":"2025"]; y = 4; orders = u.orders.sum() / y; fd = float(u.lots.mean()) * 2 * np.mean([252 / h for h in (10, 21, 42)]); rd = 2 * u.report.sum() / y; se = 2 * u.bought.sum() / y; paid = .0005 * (fd + rd + se)
print(f"orders a year {orders:.0f}, traded a year, times the desk's money: drift {fd:.1f} report day {rd:.1f} session {se:.1f}; charged {100*paid:.2f}% of it")
for acc in (34500, 50000, 100000, 250000):
    d = acc * .2922; ex = max(orders * .35 - paid * d, 0); f = USE.fd_orders["2022":"2025"].sum() / y * .35; e2 = max(f - .0005 * float(USE.fd_lots["2022":"2025"].mean()) * 2 * 14.4 * acc * .32, 0); print(f"account ${acc:,}: desk ${d:,.0f}, commissions ${orders*.35:.0f}, more than charged ${ex:.0f} = {100*ex/acc:.2f}% of the account a year | Filing Drift alone {100*e2/acc:.2f}%")
