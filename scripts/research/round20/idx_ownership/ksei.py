"""KSEI monthly holdings by investor type ("Unduh Kepemilikan Efek"): one zip a month, last business day. The list page shows 2023 on; older months are asked for by name.
Two public hosts serve the same file; both are slow, so one request at a time, with pauses. A 404 on the likely dates means the month is not offered."""
import pathlib, subprocess, sys, time
import pandas as pd
H = pathlib.Path(__file__).parent; D = H / "data/ksei"; D.mkdir(parents=True, exist_ok=True)
HOST = ["https://web.ksei.co.id/Download/"]
def one(name):
    o = D / name; t = D / (name + ".part")
    for h in HOST:
        r = subprocess.run(["curl", "-s", "-L", "-A", "paper-research-reader", "--connect-timeout", "20", "--speed-limit", "50", "--speed-time", "25", "-m", "150", "-o", str(t), "-w", "%{http_code}", h + name], capture_output=True, text=True); time.sleep(1.2)
        if t.exists() and t.read_bytes()[:2] == b"PK": t.rename(o); return "ok"
        code = r.stdout.strip(); t.unlink(missing_ok=True)
        if code == "404" and h == HOST[0]: continue
    return code
if __name__ == "__main__":
    lo, hi = sys.argv[1], sys.argv[2]
    for rnd in range(5):
        left = 0
        for ym in reversed(pd.period_range(lo, hi, freq="M")):
            if list(D.glob(f"BalanceposEfek{ym.year}{ym.month:02d}*.zip")): continue
            b = pd.bdate_range(ym.start_time, ym.end_time.normalize())[::-1]; res = []
            for d in b[:1 if rnd == 0 else 4]:
                c = one(f"BalanceposEfek{d:%Y%m%d}.zip"); res.append(c)
                if c == "ok": break
            left += c != "ok"; print(ym, res, flush=True)
        if not left: break
