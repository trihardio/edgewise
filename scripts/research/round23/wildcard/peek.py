import pyarrow.parquet as pq,sys,json,collections
from pathlib import Path
H=Path(__file__).resolve().parent
f=[x['path'] for x in json.load(open(H/'data/lop_tree.json')) if x['type']=='file']; c=collections.defaultdict(list)
for p in f: c['/'.join(p.split('/')[:2]) if '1min' in p else p.split('/')[0]].append(p)
for k,v in c.items(): print(k,len(v),v[0],v[-1])
for f in sys.argv[1:]: t=pq.read_table(H/f); print(f[-20:],t.shape,t.schema.names,[str(x) for x in t.schema.types]); print(t.slice(500,2).to_pylist())
