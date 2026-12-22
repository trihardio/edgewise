"""Round 16 phase 2, index futures (NQ, ES): loader, slices, the fixed score. Reuses W1 and lit_amd code unchanged.

- Bars: W1 `common.bars` (lit_amd `lib.load_lse`, LSE 1m continuous front month).
- Costs: W1 / lit_amd formula, one fill = 0.25 pt + $2.25 / point value: NQ 0.3625 pt, ES 0.295 pt; 2x doubles it.
- Slices (PHASE2.md): design = sessions before 2023-01-01, split by the New York entry date: choose = odd calendar
  months, check = even calendar months. Validation = 2023-01-01 on (read once, after FREEZE.md).
- Score (PHASE2.md, fixed): demo-account return per year at 1x costs on the slice: lit_amd `round3.demo` (100,000 USD,
  config/risk.yaml account limits, one position per instrument), 0.25% risk a trade, compounded; return per year =
  (end / start) ** (1 / years) - 1 with years = the slice's calendar months / 12 (choose 3.0, check 3.0, design 6.0,
  validation 2023-01-01 .. last bar). Max drawdown and trades a year beside it. A size weight `w` (1 unless a sizing
  rule sets it) scales the account R: pnl = equity x risk% x r x w.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
W1 = HERE.parent / "w1_nq"
sys.path.insert(0, str(W1))
import common as C  # noqa: E402
from common import stats  # noqa: E402

sys.path.insert(0, str(C.LIT))
import round3  # noqa: E402

INSTS = ("NQ", "ES")
COST = {"NQ": 0.3625, "ES": 0.295}
DESIGN_END = pd.Timestamp("2023-01-01").date()
OUT = HERE / "out"
OUT.mkdir(exist_ok=True)


def bars(inst: str) -> pd.DataFrame:
    return C.bars(inst)


def valid_years() -> float:
    last = max(bars(i).index.max() for i in INSTS).tz_convert(C.NY).date()
    return (pd.Timestamp(last) - pd.Timestamp("2023-01-01")).days / 365.25


def label(tr: pd.DataFrame) -> pd.DataFrame:
    """Adds the New York entry date and the slice (choose / check / valid)."""
    tr = tr.copy()
    d = pd.DatetimeIndex(tr.entry_t).tz_convert(C.NY)
    tr["date"] = d.date
    mon = d.month.to_numpy()
    des = np.array([x < DESIGN_END for x in tr["date"]])
    tr["slice"] = np.where(~des, "valid", np.where(mon % 2 == 1, "choose", "check"))
    if "w" not in tr:
        tr["w"] = 1.0
    tr["filled"] = True
    return tr


def pick(tr: pd.DataFrame, sl: str) -> pd.DataFrame:
    if sl == "design":
        return tr[tr.slice.isin(["choose", "check"])]
    return tr[tr.slice == sl]


def years(sl: str) -> float:
    return {"choose": 3.0, "check": 3.0, "design": 6.0}.get(sl) or valid_years()


def score(tr: pd.DataFrame, sl: str, risk: float = 0.25) -> dict:
    f = pick(tr, sl).sort_values("entry_t")
    yrs = years(sl)
    if f.empty:
        return dict(slice=sl, n=0)
    acct = pd.DataFrame({"filled": True, "entry_t": pd.to_datetime(f.entry_t, utc=True),
                         "exit_t": pd.to_datetime(f.exit_t, utc=True), "inst": f.inst.to_numpy(),
                         "r": f.r.to_numpy(float) * f.w.to_numpy(float)})
    d = round3.demo(acct, risk)
    s = stats.summary(pd.DataFrame({"filled": True, "r": f.r.to_numpy(float),
                                    "entry_t": pd.to_datetime(f.entry_t, utc=True),
                                    "exit_t": pd.to_datetime(f.exit_t, utc=True)}))
    # from the demo's end equity (whole dollars), not its 2-decimal total_pct: the 5% bar can be decided in the 4th
    # decimal (pass 3, S2-p3b); ret_yr is kept to 4 decimals
    ret = ((d["end_equity"] / 100_000.0) ** (1 / yrs) - 1) * 100 if d["end_equity"] > 0 else -100.0
    return dict(slice=sl, risk=risk, n=len(f), n_yr=round(len(f) / yrs, 1), ret_yr=round(ret, 4),
                dd=d["max_dd_pct"], total_pct=d["total_pct"], taken=d["taken"], halted=d["halted"],
                mean_r=s["mean_r"], mean_rw=round(float(acct.r.mean()), 4), pf=s["pf"], win=s["win"],
                be_win=s["be_win"], days=int(pd.Series(f["date"]).nunique()))


def day_table(inst: str) -> pd.DataFrame:
    """Per session date, all known before the open: regime label (W1, prior-day closes), sd14 (std of the last 14
    daily RTH close returns, up to the prior close; roll jumps are not removed), vt = clip(median sd14 of the prior 250
    sessions / sd14, 0.5, 2)."""
    g = C.grid(inst)
    ret = pd.Series(g["C"]).pct_change()
    sd14 = ret.rolling(14, min_periods=10).std().shift(1)
    med = sd14.rolling(250, min_periods=60).median()
    vt = (med / sd14).clip(0.5, 2.0).fillna(1.0)
    cp = pd.Series(g["C"]).shift(1)
    pret = cp / cp.shift(1) - 1  # the prior session's close-to-close return (known before the open)
    return pd.DataFrame({"regime": g["regime"], "sd14": sd14.to_numpy(), "vt": vt.to_numpy(), "pret": pret.to_numpy()},
                        index=pd.Index(list(g["days"]), name="date"))


def apply_weights(tr: pd.DataFrame, w_inst=None, w_regime=None, vt=False, w_pday_with=None) -> pd.DataFrame:
    """Multiplies the size weight by instrument, prior-day regime, the vol-target weight, and w_pday_with when the trade's
    side matches the sign of the prior session's return (all pre-open facts)."""
    if tr.empty:
        return tr
    tr = tr.copy()
    for inst in tr.inst.unique():
        m = (tr.inst == inst).to_numpy()
        dt_ = day_table(inst).reindex(tr.loc[m, "date"])
        w = np.ones(m.sum())
        if w_inst:
            w *= w_inst.get(inst, 1.0)
        if w_regime:
            w *= dt_.regime.map(lambda r: w_regime.get(r, 1.0)).to_numpy(float)
        if vt:
            w *= dt_.vt.to_numpy(float)
        if w_pday_with is not None:
            same = np.sign(dt_.pret.to_numpy(float)) == tr.loc[m, "side"].to_numpy(float)
            w *= np.where(same, w_pday_with, 1.0)
        tr.loc[m, "w"] = tr.loc[m, "w"].to_numpy(float) * w
        tr.loc[m, "regime"] = dt_.regime.to_numpy()
    return tr


def counts(prev: dict, cand: dict) -> dict:
    """PHASE2.md 'a pass counts when', on one slice: which way (return or drawdown) the candidate is better."""
    ret_up = cand["ret_yr"] >= prev["ret_yr"] + 0.05 * abs(prev["ret_yr"]) and cand["dd"] <= prev["dd"]
    dd_dn = cand["dd"] <= prev["dd"] - 5 and cand["ret_yr"] >= prev["ret_yr"]
    trades_ok = cand["n_yr"] >= 0.8 * prev["n_yr"]
    return dict(ret_up=bool(ret_up), dd_down=bool(dd_dn), trades_ok=bool(trades_ok))
