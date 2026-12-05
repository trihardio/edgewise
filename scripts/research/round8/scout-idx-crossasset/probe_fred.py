"""Probe FRED CSV (plain HTTP, no key): bars, first/last date, share of missing, series type. Counts only."""
import io, subprocess, pandas as pd
from pathlib import Path
CACHE = Path(__file__).resolve().parents[4] / "data/results/research/round8/scout-idx-crossasset/cache"
S = {"PCOALAUUSDM":"IMF Australian thermal coal, monthly","PCOALSAUSDM":"IMF South African coal, monthly","PNICKUSDM":"IMF nickel, monthly",
     "PTINUSDM":"IMF tin, monthly","PPOILUSDM":"IMF palm oil, monthly","PCOPPUSDM":"IMF copper, monthly","PIORECRUSDM":"IMF iron ore, monthly",
     "PPULPUSDM":"IMF pulp?","PRUBBUSDM":"IMF rubber, monthly","DCOILBRENTEU":"EIA Brent daily","DCOILWTICO":"EIA WTI daily","DGS10":"US 10y daily",
     "DTWEXBGS":"Fed broad dollar daily","DTWEXEMEGS":"Fed EM dollar daily","DEXINUS":"India per USD (H.10)","IRSTCB01IDM156N":"OECD Indonesia central bank rate monthly",
     "IRLTLT01IDM156N":"OECD Indonesia 10y monthly","CCUSMA02IDM618N":"OECD IDR per USD monthly","POILBREUSDM":"IMF Brent monthly","VIXCLS":"VIX daily"}
for sid, name in S.items():
    try:
        txt = subprocess.run(['curl','-s','-m','40','https://fred.stlouisfed.org/graph/fredgraph.csv?id='+sid],capture_output=True,text=True).stdout
        if not txt.startswith('observation_date'): print(sid,'BAD',txt[:40]); continue
        d = pd.read_csv(io.StringIO(txt), index_col=0, parse_dates=True)
        s = pd.to_numeric(d.iloc[:,0], errors="coerce")
        d.to_csv(CACHE/f"FRED_{sid}.csv")
        v = s.dropna()
        print(f"{sid:16} n={len(v):5} {v.index.min().date()}..{v.index.max().date()} miss={s.isna().mean():.3f} :: {name}")
    except Exception as e:
        print(sid, "ERR", str(e)[:60])
