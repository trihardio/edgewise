"""How much of the flow book is a short on alts? Not a selection step: the rule stays frozen."""
import numpy as np
import pandas as pd

import audit_book as A
import book as K

B = K.Book(seal=None)
W = A.ens(B)
x = B.pnl(W)
btc = B.ret["binance:BTCUSDT"].fillna(0)
alt = B.ret.where((B.med >= 2e6).shift(1, fill_value=False)).mean(axis=1).fillna(0)
for a, b in (("2020-09", "2023-12"), ("2024-01", "2026-11")):
    y, M = x[a:b], pd.DataFrame({"btc": btc, "alt": alt})[a:b]
    X = np.column_stack([np.ones(len(y)), M])
    co, *_ = np.linalg.lstsq(X, y, rcond=None)
    res = y - X @ co
    se = np.sqrt(np.diag(np.linalg.inv(X.T @ X)) * res.var(ddof=3))
    al = res + co[0]
    print(a, b, f"alts {M.alt.mean()*365:+.0%}/yr BTC {M.btc.mean()*365:+.0%}/yr | beta btc {co[1]:+.2f} alt {co[2]:+.2f} | "
          f"raw {y.mean()*365:+.1%} sr {y.mean()/y.std()*365**.5:.2f} -> alpha {co[0]*365:+.1%}/yr t {co[0]/se[0]:.1f} sr {al.mean()/al.std()*365**.5:.2f}")
    up = M.alt.resample("ME").sum() > 0
    m = y.resample("ME").sum() * 100
    print(f"   months alts rose: n{up.sum()} book {m[up].mean():+.2f}% a month, {(m[up]>0).mean():.0%} up | alts fell: n{(~up).sum()} book {m[~up].mean():+.2f}%, {(m[~up]>0).mean():.0%} up")
