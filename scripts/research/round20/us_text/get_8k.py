"""Every 8-K since 2004 with its acceptance second and item codes: public copy ZipLime/sec-8k-events on Hugging Face -> data/k8/.
Only the first 1.5 MB of each 4 MB file is needed (accession to item codes; the rest is links), plus the parquet footer. The gap is left as zeros in the local file: read only the columns in COLS.
One request at a time at half the labs' speed cap. A dropped connection goes on from the byte where it stopped."""
import sys, time, urllib.request
from pathlib import Path
import pyarrow.parquet as pq
H = Path(__file__).parent; sys.path.insert(0, str(H.parent)); import net
D = H / "data/k8"; D.mkdir(parents=True, exist_ok=True); U = "https://huggingface.co/datasets/ZipLime/sec-8k-events/resolve/main/"
COLS = ["accession_no", "cik", "filing_date", "accepted_at_et", "knowledge_date", "is_amendment", "items_raw", "item_count"]
def part(url, a, z, tries=40):
    b = b""
    for i in range(tries):
        try:
            t0, k = time.monotonic(), 0
            with urllib.request.urlopen(urllib.request.Request(url, headers={**net.AGENT, "Range": f"bytes={a + len(b)}-{z}"}), timeout=20) as r:
                size = int(r.headers["Content-Range"].split("/")[1]); end = min(z, size - 1)
                while c := r.read(32768): b += c; k += len(c); time.sleep(max(0., 2 * k / net.RATE - (time.monotonic() - t0)))
            if a + len(b) == end + 1: return b, size
        except OSError as e: print("drop at", len(b) >> 10, str(e)[:50], flush=True); time.sleep(2 + i)
    raise SystemExit("gave up")
if __name__ == "__main__":
    for i in range(36):
        o = D / f"filings_part-{i:05d}.parquet"
        if o.exists(): continue
        u = U + f"data/filings/part-{i:05d}.parquet"; size = part(u, 0, 3)[1]; tail = part(u, size - 65536, size - 1)[0]; n = int.from_bytes(tail[-8:-4], "little"); assert n + 8 <= len(tail), n
        t = o.with_suffix(".part"); f = t.open("wb"); f.truncate(size); f.seek(size - 65536); f.write(tail); f.flush(); g = pq.ParquetFile(t).metadata; assert g.num_row_groups == 1; rg = g.row_group(0)
        end = max((c.dictionary_page_offset or c.data_page_offset) + c.total_compressed_size for c in (rg.column(j) for j in range(g.num_columns)) if c.path_in_schema in COLS)
        f.seek(0); f.write(part(u, 0, end + 64)[0]); f.close(); assert pq.read_table(t, columns=COLS).num_rows == g.num_rows; t.rename(o); print(o.name, end >> 10, time.strftime("%H:%M:%S"), flush=True)
