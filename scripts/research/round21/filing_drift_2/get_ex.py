"""Text of every earnings release (exhibits filed under item 2.02) since 1 January 2026: public copy ZipLime/sec-8k-events, one file at a time -> data/ex/NNN.parquet"""
import json
import pyarrow.compute as pc
from hf import *
B = "https://huggingface.co/datasets/ZipLime/sec-8k-events/resolve/main/"; O = D / "ex"; O.mkdir(exist_ok=True)
fs = json.load(urllib.request.urlopen(urllib.request.Request("https://huggingface.co/api/datasets/ZipLime/sec-8k-events/tree/main/data/exhibits", headers=net.AGENT))); n = 0
for f in fs:
    p = O / (f["path"][-13:-8] + ".parquet")
    if p.exists(): continue
    b = net.get(B + f["path"]); t = pq.read_table(io.BytesIO(b), columns=["accession_no", "cik", "exhibit_type", "exhibit_number", "description", "text", "linked_item_codes", "accepted_at"])
    c = t["linked_item_codes"]; s = pc.binary_join(c, ",") if "list" in str(c.type) else pc.cast(c, "string"); t = t.filter(pc.and_kleene(pc.match_substring(s, "2.02"), pc.is_valid(t["text"]))); n += t.num_rows
    q = p.with_suffix(".tmp"); pq.write_table(t, q, compression="zstd"); q.rename(p); print(p.name, t.num_rows, n, time.strftime("%H:%M:%S"), flush=True)
