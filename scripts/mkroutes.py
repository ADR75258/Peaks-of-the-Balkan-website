# Redraws every stage GPX so it starts and ends at the booked guesthouses:
# the old track is kept between the points nearest to each guesthouse, and the gaps are routed on the
# OpenStreetMap path network (Overture segments). Heights from AWS Terrarium DEM.
# mkroutes.py <seg.geojson> <plan.json>   (plan.json: see PLAN below; writes tracks.json)
import json, math, os, sys, io, urllib.request
import numpy as np, networkx as nx
from PIL import Image

SEG, OUT = sys.argv[1], sys.argv[2]
CACHE = os.path.join(os.path.dirname(os.path.abspath(SEG)), 'dem'); os.makedirs(CACHE, exist_ok=True)
R = 6371000.0
def dist(a, b):  # metres, (lat, lon)
    t = math.pi / 180; x = math.sin((b[0]-a[0])*t/2)**2 + math.cos(a[0]*t)*math.cos(b[0]*t)*math.sin((b[1]-a[1])*t/2)**2
    return 2 * R * math.asin(math.sqrt(x))

# ---- graph -------------------------------------------------------------------------------------
PAVED = {'primary', 'secondary', 'tertiary', 'trunk', 'motorway', 'residential', 'unclassified', 'living_street', 'service', 'pedestrian'}
COST = {'path': 1.0, 'footway': 1.0, 'bridleway': 1.0, 'steps': 1.1, 'track': 1.1, 'unknown': 1.3, 'service': 1.5, 'residential': 1.6,
        'unclassified': 1.6, 'living_street': 1.6, 'pedestrian': 1.4, 'tertiary': 2.5, 'secondary': 4, 'primary': 6, 'trunk': 9, 'motorway': 99}
G = nx.Graph()
for f in json.load(open(SEG))['features']:
    p = f['properties']
    if p['subtype'] != 'road': continue
    cl = p['class'] or 'unknown'
    surf = ' '.join(s or '' for s in p.get('surface') or [])
    paved = ('paved' in surf and 'unpaved' not in surf) or (cl in PAVED and not any(k in surf for k in ('unpaved', 'gravel', 'dirt', 'ground', 'grass')))
    gs = [f['geometry']['coordinates']] if f['geometry']['type'] == 'LineString' else f['geometry']['coordinates'] if f['geometry']['type'] == 'MultiLineString' else []
    for line in gs:
        pts = [(round(c[1], 6), round(c[0], 6)) for c in line]
        for a, b in zip(pts, pts[1:]):
            if a != b: G.add_edge(a, b, L=dist(a, b), cl=cl, paved=paved)
NODES = np.array(list(G.nodes)); NL = list(G.nodes)
def nearest(q):
    d = (NODES[:, 0] - q[0])**2 + ((NODES[:, 1] - q[1]) * math.cos(math.radians(q[0])))**2
    return NL[int(d.argmin())]

def route(a, b, avoid_paved=1.0):
    na, nb = nearest(a), nearest(b)
    w = lambda u, v, e: e['L'] * COST.get(e['cl'], 1.3) ** avoid_paved
    path = nx.astar_path(G, na, nb, heuristic=lambda u, v: dist(u, v), weight=w)
    return [tuple(a)] + path + [tuple(b)]

# ---- DEM ---------------------------------------------------------------------------------------
Z = 13
def tile(x, y):
    p = os.path.join(CACHE, f'{Z}_{x}_{y}.png')
    if not os.path.exists(p):
        open(p, 'wb').write(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png', timeout=30).read())
    a = np.asarray(Image.open(p).convert('RGB'), dtype=np.float64)
    return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
TC = {}
def ele(lat, lon):  # bilinear
    n = 256 * 2 ** Z
    x = (lon + 180) / 360 * n - .5; y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n - .5
    def px(X, Y):
        k = (X // 256, Y // 256)
        if k not in TC: TC[k] = tile(*k)
        return TC[k][Y % 256, X % 256]
    x0, y0 = int(math.floor(x)), int(math.floor(y)); fx, fy = x - x0, y - y0
    return (px(x0, y0) * (1-fx) * (1-fy) + px(x0+1, y0) * fx * (1-fy) + px(x0, y0+1) * (1-fx) * fy + px(x0+1, y0+1) * fx * fy)

# ---- helpers -----------------------------------------------------------------------------------
def cut_start(trk, q):  # first index close to the minimum distance to q
    d = [dist(p, q) for p in trk]; m = min(d); return next(i for i, x in enumerate(d) if x <= m + 60)
def cut_end(trk, q):
    d = [dist(p, q) for p in trk]; m = min(d); return max(i for i, x in enumerate(d) if x <= m + 60)
def best_join(trk, q):  # start index that makes connector + rest of the old track shortest (for a guesthouse off the trail)
    src = nearest(q); w = lambda u, v, e: e['L'] * COST.get(e['cl'], 1.3)
    D = nx.single_source_dijkstra_path_length(G, src, cutoff=8000, weight=w)
    along = [0.0]
    for a, b in zip(trk, trk[1:]): along.append(along[-1] + dist(a, b))
    best = min(range(len(trk)), key=lambda i: D.get(nearest(trk[i]), 1e9) + dist(nearest(trk[i]), trk[i]) - along[i])
    return best
def densify(pts, step=20):
    out = [pts[0]]
    for a, b in zip(pts, pts[1:]):
        L = dist(a, b); n = max(1, int(L // step))
        out += [(a[0] + (b[0]-a[0]) * k / n, a[1] + (b[1]-a[1]) * k / n) for k in range(1, n + 1)]
    return out
def dp(pts, tol):  # Douglas-Peucker in metres (local equirectangular)
    if len(pts) < 3: return pts
    c = math.cos(math.radians(pts[0][0])); P = np.array([(p[0] * 111195, p[1] * 111195 * c) for p in pts])
    keep = np.zeros(len(pts), bool); keep[0] = keep[-1] = True; st = [(0, len(pts) - 1)]
    while st:
        i, j = st.pop()
        if j <= i + 1: continue
        a, b = P[i], P[j]; ab = b - a; L = np.hypot(*ab) or 1e-9
        d = np.abs(ab[0] * (P[i+1:j, 1] - a[1]) - ab[1] * (P[i+1:j, 0] - a[0])) / L
        k = int(d.argmax())
        if d[k] > tol: keep[i + 1 + k] = True; st += [(i, i + 1 + k), (i + 1 + k, j)]
    return [p for p, k in zip(pts, keep) if k]
GRID = {}  # ~10 m samples of every edge, bucketed per 0.001 degree, for the asphalt count
for a, b, e in G.edges(data=True):
    n = max(1, int(e['L'] // 10))
    for k in range(n + 1):
        p = (a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n)
        GRID.setdefault((int(p[0] * 1000), int(p[1] * 1000)), []).append((p, e['paved']))
def on_paved(p):
    best = (25.0, False); gx, gy = int(p[0] * 1000), int(p[1] * 1000)
    for i in (-1, 0, 1):
        for j in (-1, 0, 1):
            for q, pv in GRID.get((gx + i, gy + j), ()):
                d = dist(p, q)
                if d < best[0]: best = (d, pv)
    return best[1]
def paved_km(dense):
    return sum(dist(a, b) for a, b in zip(dense, dense[1:]) if on_paved(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))) / 1000

def build(spec):
    old = [tuple(p[:2]) for p in spec['old']] if spec.get('old') else None
    A, B = tuple(spec['from']), tuple(spec['to'])
    pts = []
    if old:
        i = best_join(old, A) if spec.get('join') else cut_start(old, A)
        j = cut_end(old, B) if spec.get('cut_end', True) else len(old) - 1
        mid = old[i:j + 1]
        head = route(A, mid[0]) if dist(A, mid[0]) > 40 else [A]
        tail = route(mid[-1], B) if dist(mid[-1], B) > 40 else [B]
        extra = []
        for w in spec.get('then', []):  # extra legs routed after the old track, before the guesthouse
            extra += route((extra or mid)[-1], tuple(w))[1:]
        if extra: tail = route(extra[-1], B)
        pts = head + mid[1:] + extra + tail[1:]
    else:
        way = [A] + [tuple(w) for w in spec.get('via', [])] + [B]
        for a, b in zip(way, way[1:]): pts += route(a, b, spec.get('avoid', 1.0))[0 if not pts else 1:]
    dense = densify(pts, 15)
    asf = paved_km(dense)
    e = np.array([ele(*p) for p in dense]); k = np.ones(7) / 7
    e = np.convolve(np.pad(e, 3, mode='edge'), k, 'valid')
    full = [(round(p[0], 5), round(p[1], 5), int(round(z))) for p, z in zip(dense, e)]
    simple = dp([(p[0], p[1]) for p in full], 12); idx = {(p[0], p[1]): p for p in full}
    punten = [list(idx[p]) for p in simple]
    km = sum(dist(a, b) for a, b in zip(full, full[1:])) / 1000
    up = sum(max(0, b[2] - a[2]) for a, b in zip(punten, punten[1:])); dn = sum(max(0, a[2] - b[2]) for a, b in zip(punten, punten[1:]))
    return {'full': full, 'punten': punten, 'km': round(km, 2), 'up': up, 'dn': dn, 'max': max(p[2] for p in full), 'asfalt': round(asf, 1)}

if __name__ == '__main__':
    plan = json.load(open(sys.argv[3]))
    res = {}
    for key, spec in plan.items():
        r = build(spec); res[key] = r
        print(key, r['km'], 'km', '+%d/-%d' % (r['up'], r['dn']), 'max', r['max'], 'asfalt', r['asfalt'], len(r['punten']), 'pts', file=sys.stderr)
    json.dump(res, open(OUT, 'w'))
