"""Vietnam, every HOSE/HNX/UPCOM stock each day in one 49 MB file (cafef.vn), dead ones included if the file keeps them (checked in build_vn.py)."""
import sys, pathlib
B = pathlib.Path(__file__).parent; sys.path.insert(0, str(B.parent))
from net import get
p = get('https://cafef1.mediacdn.vn/data/ami_data/20261222/CafeF.SolieuGD.Raw.Upto22122026.zip', B / 'data/vn/unadj.zip', timeout=120, tries=8)
print(p.stat().st_size)
import zipfile
z = zipfile.ZipFile(p)
for i in z.infolist(): print(i.filename, i.file_size)
