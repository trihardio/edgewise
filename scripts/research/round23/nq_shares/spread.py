"""Real spread of the four funds from printed trades (LSE has trades, no quotes): Roll's estimate, 2 x sqrt(-cov of price steps), and the usual size of a price change. Twenty-second windows on three days of December 2026."""
import sys, time
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(__file__).resolve().parents[4]; sys.path.insert(0, str(ROOT / "src"))
from lemma.data import lse
c = lse.client(); out = []
for sec, tms in (("10:00", 15), ("12:30", 17), ("15:00", 20), ("16:05", 21), ("08:35", 13)):
    hh = {"10:00": "15:00:00", "12:30": "17:30:00", "15:00": "20:00:00", "16:05": "21:05:00", "08:35": "13:35:00"}[sec]
    for day in ("2026-12-15", "2026-12-18", "2026-12-22"):
        for s in ("QQQ", "SPY", "QQQM", "SPYM"):
            a = pd.Timestamp(f"{day}T{hh}Z"); b = a + pd.Timedelta(seconds=20 if s in ("QQQ", "SPY") and sec not in ("16:05", "08:35") else 180)
            for _ in range(20):
                try: r = c.rows("us_stocks", s, "tick", a.strftime("%Y-%m-%dT%H:%M:%SZ"), b.strftime("%Y-%m-%dT%H:%M:%SZ")); break
                except Exception as e:
                    r = []
                    if "404" in str(e): break
                    time.sleep(5)
            time.sleep(1.2)
            if len(r) < 20: out.append(dict(sym=s, t=sec, n=len(r))); continue
            p = np.array([x["price"] for x in r if x.get("size", 0) > 0], float); d = np.diff(p); d = d[np.abs(d) < .003 * p[0]]; cov = np.cov(d[1:], d[:-1])[0, 1]; z = np.abs(d[d != 0])
            out.append(dict(sym=s, t=sec, n=len(p), price=p[0], roll=200 * np.sqrt(max(0, -cov)), step=100 * np.median(z) if len(z) else 0))
t = pd.DataFrame(out); t.to_csv(Path(__file__).parent / "data/spread.csv", index=False); g = t.groupby(["sym", "t"])[["n", "price", "roll", "step"]].median().round(2); g["roll_bp"] = (g.roll / g.price * 100).round(2); print("cents"); print(g.to_string())
