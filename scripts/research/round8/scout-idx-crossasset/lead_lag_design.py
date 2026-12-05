"""Round 8 scout, DESCRIPTIVE lead-lag check on DESIGN dates only (decision dates 2018-01-01..2026-11-27).
Everything is sliced at >= 2018-01-01 BEFORE any computation: no pre-2018 bar is used, not even as warm-up
(so r20 starts late Jan 2018 and SMA200 starts about Oct 2018). Nothing is tuned: 1 signal horizon (20 sessions), 1 target (5 sessions).
Timing A (strict): signal uses commodity bars dated <= D-1 (all closed before IDX close D); target = IDX basket close(D) -> close(D+5).
Timing B (pre-open): signal uses commodity bars dated <= D (US/LME/CME closes of D come before IDX open D+1); target = close(D+1) -> close(D+6),
 i.e. skips the first session so the overnight reaction at the open is not counted (conservative).
Sampling: every 5th decision date (non-overlapping); the 5 phases are all reported as min..max.
Basket = equal-weight mean of member daily returns (adjusted close, volume>0), members = survivors on Yahoo today (survivorship caveat)."""
import json, numpy as np, pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]
C = ROOT / "data/results/research/round8/scout-idx-crossasset/cache"
START, END = pd.Timestamp("2018-01-01"), pd.Timestamp("2026-11-27")
def ld(t, col="Close"):
    d = pd.read_csv(C/(t.replace("^","_").replace("=","_")+".csv"), index_col=0, parse_dates=True)
    s = d[col].dropna(); s.index = s.index.tz_localize(None) if s.index.tz else s.index
    return s[(s.index >= START) & (s.index <= END)]
def basket(tks):
    rs = {}
    for t in tks:
        d = pd.read_csv(C/(t.replace(".","_")+".csv") if False else C/(t.replace("^","_").replace("=","_")+".csv"), index_col=0, parse_dates=True)
        d = d[(d.index >= START) & (d.index <= END)]
        r = d["Adj Close"].pct_change(); r[(d["Volume"] == 0)] = np.nan; r = r.clip(-0.4, 0.4)
        rs[t] = r
    df = pd.DataFrame(rs); return df.mean(axis=1, skipna=True), df.notna().sum(axis=1)
BASK = {"coal": ["ADRO.JK","ITMG.JK","PTBA.JK","BUMI.JK","INDY.JK","HRUM.JK"], "nickel": ["INCO.JK","ANTM.JK"],
        "cpo": ["AALI.JK","LSIP.JK","SIMP.JK","DSNG.JK"], "gold": ["ANTM.JK","MDKA.JK","BRMS.JK","PSAB.JK"],
        "oilgas": ["MEDC.JK","ENRG.JK","ELSA.JK","AKRA.JK"], "banks": ["BBCA.JK","BBRI.JK","BMRI.JK","BBNI.JK"]}
PAIRS = [("coal","MTF=F"),("coal","WHC.AX"),("coal","NHC.AX"),("nickel","NICK.L"),("cpo","CPO=F"),("cpo","ZL=F"),
         ("gold","GC=F"),("oilgas","BZ=F"),("banks","IDR=X"),("banks","^TNX"),("banks","DX-Y.NYB"),("coal","IDR=X")]
def asof_prior(sig, dates, lag_cal):  # value known by calendar date D-lag_cal (strictly bar date <= D-lag_cal)
    pos = sig.index.searchsorted(dates - pd.Timedelta(days=lag_cal), side="right") - 1
    v = pd.Series(np.where(pos >= 0, sig.values[np.clip(pos,0,None)], np.nan), index=dates)
    age = (dates - pd.Timedelta(days=lag_cal)) - sig.index[np.clip(pos,0,None)]  # stale guard: bar older than 7 calendar days -> NaN
    return v.where(age <= pd.Timedelta(days=7))
def run():
    out = []
    for bname, tk in PAIRS:
        r, n = basket(BASK[bname]); r = r.dropna(); r = r[n.reindex(r.index) >= 2] if len(BASK[bname]) > 1 else r
        px = ld(tk)
        sig = {"r20": np.log(px / px.shift(20)), "sma200": (px / px.rolling(200).mean() - 1)}
        if tk == "^TNX": sig["r20"] = px - px.shift(20)
        D = r.index; cum = (1 + r).cumprod()
        for timing, lag, off in (("A", 1, 0), ("B", 0, 1)):
            fwd = pd.Series(cum.shift(-(off + 5)).values / cum.shift(-off).values - 1, index=D)
            for sname, s in sig.items():
                x = asof_prior(s.dropna(), D, lag)  # lag days: A uses bars dated <= D-1 ; B uses <= D
                df = pd.DataFrame({"x": x, "f": fwd}).dropna()
                if len(df) < 100: out.append({"basket":bname,"series":tk,"timing":timing,"signal":sname,"n":len(df)}); continue
                cors, hit = [], []
                for ph in range(5):
                    q = df.iloc[ph::5]; cors.append(q["x"].corr(q["f"], method="spearman"))
                q = df.iloc[0::5]
                up, dn = q[q.x > 0]["f"], q[q.x <= 0]["f"]
                yr = {int(y): round(g["x"].corr(g["f"], method="spearman"), 2) for y, g in q.groupby(q.index.year) if len(g) >= 20}
                out.append({"basket":bname,"series":tk,"timing":timing,"signal":sname,"n_dec":len(df),"n_nonoverlap":len(q),
                  "spearman_phase_min":round(min(cors),3),"spearman_phase_max":round(max(cors),3),
                  "fwd5_mean_when_x_up_pct":round(100*up.mean(),2),"n_up":len(up),"fwd5_mean_when_x_down_pct":round(100*dn.mean(),2),"n_dn":len(dn),
                  "by_year_spearman":yr, "first_signal_date":str(df.index.min().date()), "last_decision":str(df.index.max().date())})
    (ROOT/"data/results/research/round8/scout-idx-crossasset/lead_lag_design.json").write_text(json.dumps(out, indent=1))
    for o in out:
        if "n_dec" in o:
            print(f'{o["basket"]:6}{o["series"]:9}{o["timing"]}{o["signal"]:7} rho[{o["spearman_phase_min"]:+.2f},{o["spearman_phase_max"]:+.2f}] up {o["fwd5_mean_when_x_up_pct"]:+.2f}%({o["n_up"]}) dn {o["fwd5_mean_when_x_down_pct"]:+.2f}%({o["n_dn"]}) n={o["n_nonoverlap"]}')
        else: print(o["basket"], o["series"], o["timing"], o["signal"], "too few", o["n"])
if __name__ == "__main__": run()
