# Pulls Overture Maps (OSM-derived) water features for the trail area from S3 with HTTP range reads.
import sys, io, json, re, urllib.request
sys.path.insert(0, sys.argv[1])
import pyarrow.parquet as pq
from shapely import wkb
from shapely.geometry import box, mapping

B = (20.02, 42.58, 20.24, 42.72)
BASE = 'https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/'
PRE = 'release/2026-11-18.0/' + sys.argv[3] + '/'
WANT = ["id","connectors",'geometry', 'bbox', 'subtype', 'class', 'names']

class RangeFile(io.RawIOBase):
    def __init__(self, url, size): self.url, self.size, self.pos = url, size, 0
    def readable(self): return True
    def seekable(self): return True
    def tell(self): return self.pos
    def seek(self, off, whence=0):
        self.pos = off if whence == 0 else self.pos + off if whence == 1 else self.size + off
        return self.pos
    def readinto(self, b):
        n = min(len(b), self.size - self.pos)
        if n <= 0: return 0
        req = urllib.request.Request(self.url, headers={'Range': f'bytes={self.pos}-{self.pos + n - 1}'})
        d = urllib.request.urlopen(req, timeout=120).read()
        b[:len(d)] = d; self.pos += len(d); return len(d)

lst = urllib.request.urlopen(BASE + '?list-type=2&prefix=' + PRE, timeout=60).read().decode()
files = list(zip(re.findall(r'<Key>([^<]+)', lst), map(int, re.findall(r'<Size>(\d+)', lst))))
feats, area = [], box(*B)
for key, size in files:
    f = pq.ParquetFile(io.BufferedReader(RangeFile(BASE + key, size), buffer_size=1 << 20))
    names = f.schema_arrow.names
    md = f.metadata
    col = {md.row_group(0).column(j).path_in_schema: j for j in range(md.row_group(0).num_columns)}
    hit = []
    for r in range(md.num_row_groups):
        st = lambda c: md.row_group(r).column(col[c]).statistics
        x0, x1, y0, y1 = st('bbox.xmin'), st('bbox.xmax'), st('bbox.ymin'), st('bbox.ymax')
        if x0.min <= B[2] and x1.max >= B[0] and y0.min <= B[3] and y1.max >= B[1]: hit.append(r)
    print(key[-40:], len(hit), 'hit', file=sys.stderr) if hit else None
    for r in hit:
        t = f.read_row_group(r, columns=[c for c in WANT if c in names]).to_pylist()
        for row in t:
            bb = row['bbox']
            if bb['xmin'] > B[2] or bb['xmax'] < B[0] or bb['ymin'] > B[3] or bb['ymax'] < B[1]: continue
            g = wkb.loads(row['geometry']).intersection(area)
            if g.is_empty: continue
            nm = (row.get('names') or {}).get('primary')
            feats.append({'type': 'Feature', 'geometry': mapping(g), 'properties': {'subtype': row.get('subtype'), 'class': row.get('class'), 'name': nm, 'id': row.get('id'), 'conn': [c['connector_id'] for c in (row.get('connectors') or [])]}})
json.dump({'type': 'FeatureCollection', 'features': feats}, open(sys.argv[2], 'w'))
print(len(feats), 'features')
