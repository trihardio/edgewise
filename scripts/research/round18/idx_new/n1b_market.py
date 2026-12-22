"""N1b: does market-wide net foreign flow time the IHSG or the tier? Design 2020-2024. Flow over 5/20/60 sessions as a share of value; signal at close t, held from close t+1."""
from xlib import *
m = load(); idx = m["R"].index; net = ((m["fbuy"] - m["fsell"]) * m["R"]).sum(axis=1); val = m["value"].sum(axis=1); X = m["X"]; u = m["ret"].where(m["liq"].shift(1)).mean(axis=1); xr = X.pct_change()
print("first liq", m["liq"].sum(axis=1).gt(30).idxmax().date())
for n in (5, 20, 60):
    s = net.rolling(n).sum() / val.rolling(n).sum()
    for nm, g in (("above 0", s > 0), ("above own 250d median", s > s.rolling(250, min_periods=120).median())):
        on = g.shift(2, fill_value=False) & s.shift(2).notna(); off = ~g.shift(2, fill_value=True); o = odd(idx)
        f = lambda r, k: 252 * 100 * r[k].mean()
        print(f"flow{n:2d} {nm:22s} on {on.mean():.2f} | IHSG on/off odd {f(xr, on & o):+.0f}/{f(xr, off & o):+.0f} even {f(xr, on & ~o):+.0f}/{f(xr, off & ~o):+.0f} | tier on/off odd {f(u, on & o):+.0f}/{f(u, off & o):+.0f} even {f(u, on & ~o):+.0f}/{f(u, off & ~o):+.0f} (annualised %, held {f(xr, o):+.0f}/{f(xr, ~o):+.0f})  switches/yr {g.astype(int).diff().abs().sum() / 5:.0f}")
