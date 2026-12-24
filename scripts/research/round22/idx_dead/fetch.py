"""Daily bars (Yahoo copy of January 2023, public Kaggle set muamkh/ihsgstockdata, CC BY-NC 4.0) for names the panel has no history for, plus some it has, as a check. One small file at a time."""
import pathlib, time, urllib.request, pandas as pd
D = pathlib.Path("scripts/research/round22/idx_dead/data"); O = D / "kaggle_daily"; O.mkdir(exist_ok=True)
n = pd.read_parquet(D / "need.parquet"); L = list(n.index[n.kaggle]) + "BBCA BBRI TLKM ADHI WSKT WIKA META SMCB INAF KAEF ANTM PTBA MAPI ELSA BUMI".split(); bad = []
for i, c in enumerate(L):
    f = O / f"{c}.csv"
    if f.exists(): continue
    u = f"https://www.kaggle.com/api/v1/datasets/download/muamkh/ihsgstockdata?fileName=daily%2F{c}.csv"
    for k in range(3):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "paper-research-reader"}), timeout=60).read(); assert b.startswith(b"timestamp"), b[:40]; t = f.with_suffix(".tmp"); t.write_bytes(b); t.rename(f); break
        except Exception as e: err = repr(e)[:80]; time.sleep(3 + 5 * k)
    else: bad.append((c, err)); print("bad", c, err, flush=True)
    if len(bad) > 5: raise SystemExit("refused, stop")
    time.sleep(1)
print("files", len(list(O.glob("*.csv"))), "bad", bad)
