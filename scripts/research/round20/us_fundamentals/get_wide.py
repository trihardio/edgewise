"""Point-in-time statements (one row = one filing x one period, 48 concepts, with the acceptance time) from Hugging Face ZipLime/company-fundamentals, built from the SEC's own
quarterly data sets. 288 files of about 0.5 MB, 133 MB in all, through the round's shared downloader (one at a time across labs, its speed cap).
Part = hash of the company, so parts 0..k are a random slice of companies."""
import sys, time; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1])); from net import get
D = Path(__file__).parent / "data/wide"; t0 = time.time(); bad = 0
todo = [(p, y) for p in range(16) for y in range(2009, 2027) if not (D / f"{y}_{p:02d}.parquet").exists()]
while todo and bad < 60:
    p, y = todo[0]
    try: get(f"https://huggingface.co/datasets/ZipLime/company-fundamentals/resolve/main/data/fundamentals_wide/period_year={y}/part-{p:05d}.parquet", D / f"{y}_{p:02d}.parquet", timeout=45)
    except Exception as e: bad += 1; print("retry", p, y, repr(e)[:90], flush=True); continue
    todo.pop(0); time.sleep(.2)
    if len(todo) % 18 == 0: print("left", len(todo), "at", round(time.time() - t0), "s", flush=True)
print("done, left", len(todo), flush=True)
