"""N5: a 5-session commodity or rupiah move of 2 sigma and more, then the matching IDX stocks. Design 2005-2019. Overseas close of the day before."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "round17/idx"))
from lib import *
import yfinance as yf
B = {"coal": ("MTF=F", "ADRO PTBA ITMG HRUM INDY BUMI BYAN DOID KKGI BSSR MBAP GEMS TOBA"), "nickel": ("NICK.L", "INCO ANTM"), "palm": ("CPO=F", "AALI LSIP SSMS SIMP TBLA BWPT SGRO DSNG PALM ANJT"),
     "soyoil": ("ZL=F", "AALI LSIP SSMS SIMP TBLA BWPT SGRO DSNG PALM ANJT"), "gold": ("GC=F", "ANTM MDKA PSAB BRMS"), "oil": ("CL=F", "MEDC ELSA ENRG PGAS RUIS RAJA"), "copper": ("HG=F", "MDKA INCO ANTM TINS"),
     "rupiah_up": ("ECB", "BBCA BBRI BMRI BBNI BBTN BSDE CTRA PWON SMRA ASRI ICBP INDF UNVR KLBF CPIN JPFA ACES ERAA"), "rupiah_dn": ("ECB", "ADRO PTBA ITMG HRUM INCO ANTM MEDC INKP TKIM AALI LSIP")}
m = load(); f = feats(m); Cf, idx = m["Cf"], m["Cf"].index; U = m["liq"] | m["mid"]; col = {c.replace("IDX:", "").replace(".JK", ""): c for c in Cf.columns}
o = pd.read_parquet(ROOT / "data/cache/brief/predict_daily.parquet"); o.index = pd.to_datetime(o.Date) if "Date" in o else pd.to_datetime(o.index); o = o[o.index < SEAL]
def px(s):
    if s == "ECB": return o["ECB:USDIDR"].dropna()
    if s in o and s != "MTF=F": return o[s].dropna()
    y = yf.download(s, start="2004-01-01", end="2020-01-01", progress=False, auto_adjust=False)["Close"].iloc[:, 0].dropna(); y.index = pd.to_datetime(y.index).tz_localize(None); return y
rows, ev = [], []
for k, (s, names) in B.items():
    try: p = px(s)
    except Exception as e: print(k, repr(e)[:80]); continue
    r = np.log(p / p.shift(5)); z = r / np.log(p / p.shift(1)).rolling(250, min_periods=120).std() / 5 ** .5
    if k == "rupiah_up": z = -z
    z = z.shift(1).reindex(idx, method="ffill", limit=3)                 # the overseas close of the day before the decision
    cs = [col[n] for n in names.split() if n in col]; tr = (z >= 2); first = tr & ~tr.shift(1, fill_value=False).rolling(10, min_periods=1).max().astype(bool)
    for h in (5, 10, 20):
        y = 100 * (Cf.shift(-1 - h) / Cf.shift(-1) - 1); b = y[cs].where(U[cs]).mean(axis=1); u = y.where(U).mean(axis=1)
        e = pd.DataFrame({"abs": b, "ex": b - u})[first & (idx >= "2005-01-01")].dropna(); od = odd(e.index)
        rows.append([k, h, len(e), e.ex[od].mean(), e.ex[~od].mean(), e.ex.mean() / (e.ex.std() / max(len(e), 1) ** .5), e["abs"][od].mean(), e["abs"][~od].mean(), (e["abs"] > 1.4).mean(), str(p.index[0].date())])
T = pd.DataFrame(rows, columns="route h n ex_odd ex_even t abs_odd abs_even win from".split()).round(2); T.to_csv("out/n5_shock.csv", index=False); print(T.to_string(index=False))
