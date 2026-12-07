"""Scout 2a: what sits under data2/ and data3/ of the bucket, and liquidationSnapshot under cm/ and data3/."""
import probe_lib as P
def show(pre, n=1):
    k, pf, st = P.s3_list(pre, delimiter=True, max_pages=n)
    print(pre, st, 'prefixes', [x[len(pre):] for x in pf][:12], 'keys', [(x[0][len(pre):], x[1]) for x in k][:5], flush=True)
    return k, pf
for pre in ['data2/data/','data3/liquidationSnapshot/','data3/liquidationSnapshot/futures/','data/futures/cm/daily/liquidationSnapshot/']:
    show(pre)
