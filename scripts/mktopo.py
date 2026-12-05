# Renders a shaded-relief topo basemap (tint + hillshade + contours) per stage from AWS Terrarium DEM tiles,
# and adds pin coordinates for the Booking lodging to each stage's info.json.
import json, math, os, re, sys, io, urllib.request, unicodedata
import numpy as np
from PIL import Image, ImageDraw
WATER = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'water.geojson')))['features']

A = sys.argv[1]  # artifact folder
CACHE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tiles')
os.makedirs(CACHE, exist_ok=True)
Z, S = 13, 3  # DEM zoom (z14 has holes here), upsample factor
CO = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'coords.json')))
key = lambda s: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower())
CK = {key(k): v for k, v in CO.items()}

def find(name):
    k = key(name)
    if k in CK: return CK[k]
    for kk, v in CK.items():
        if k[:12] and (k[:12] in kk or kk[:12] in k): return v
    return None

def gpx(lat, lon):  # global pixel at zoom Z
    n = 256 * 2 ** Z
    return (lon + 180) / 360 * n, (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n

def tile(x, y):
    p = os.path.join(CACHE, f'{Z}_{x}_{y}.png')
    if not os.path.exists(p):
        req = urllib.request.Request(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png', headers={'User-Agent': 'trip-planner/1.0'})
        open(p, 'wb').write(urllib.request.urlopen(req, timeout=30).read())
    a = np.asarray(Image.open(p).convert('RGB'), dtype=np.float64)
    return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768

STOPS = [(500, (176, 204, 150)), (900, (196, 216, 160)), (1300, (222, 226, 178)), (1700, (236, 222, 184)),
         (2000, (222, 202, 168)), (2300, (204, 190, 176)), (2600, (236, 234, 230))]

def tint(e):
    xs = [s[0] for s in STOPS]
    return np.stack([np.interp(e, xs, [s[1][c] for s in STOPS]) for c in range(3)], -1)

def render(lat0, lat1, lon0, lon1, out):
    x0, y0 = gpx(lat1, lon0); x1, y1 = gpx(lat0, lon1)
    tx0, ty0, tx1, ty1 = int(x0 // 256), int(y0 // 256), int(x1 // 256), int(y1 // 256)
    dem = np.vstack([np.hstack([tile(tx, ty) for tx in range(tx0, tx1 + 1)]) for ty in range(ty0, ty1 + 1)])
    cx0, cy0 = int(x0) - tx0 * 256, int(y0) - ty0 * 256
    dem = dem[cy0:cy0 + int(y1 - y0) + 1, cx0:cx0 + int(x1 - x0) + 1]
    if (dem < -1000).any(): raise SystemExit('DEM has nodata in this area')
    H, W = dem.shape
    im = Image.fromarray(dem.astype(np.float32), 'F').resize((round(W * S), round(H * S)), Image.BICUBIC)
    e = np.asarray(im, dtype=np.float64)
    k = np.exp(-0.5 * (np.arange(-9, 10) / 3.0) ** 2); k /= k.sum()  # gaussian, sigma 3 px: hides the DEM's blocky artefacts
    e = np.apply_along_axis(lambda r: np.convolve(np.pad(r, 9, mode='edge'), k, 'valid'), 1, e)
    e = np.apply_along_axis(lambda c: np.convolve(np.pad(c, 9, mode='edge'), k, 'valid'), 0, e)
    lat = (lat0 + lat1) / 2
    px = 156543.03 * math.cos(math.radians(lat)) / 2 ** Z / S  # metres per output pixel
    gy, gx = np.gradient(e, px)
    slope = np.arctan(np.hypot(gx, gy)); asp = np.arctan2(-gx, gy)
    az, alt = math.radians(315), math.radians(45)
    shade = np.clip(np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - asp - math.pi / 2), 0, 1)
    rgb = tint(e) * (0.45 + 0.62 * shade[..., None])
    gpix = np.hypot(*np.gradient(e)) + 1e-6  # metres per pixel step
    for step, a, w in ((50, .30, .7), (250, .62, 1.1)):
        d = np.abs(e / step - np.round(e / step)) * step / gpix  # pixel distance to nearest contour
        al = (np.clip(1 - (d - w / 2), 0, 1) * a)[..., None]
        rgb = rgb * (1 - al) + np.array([128, 92, 60]) * al
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    hh, ww = e.shape
    SS = 2  # supersampling for smooth water edges
    lay = Image.new('RGBA', (ww * SS, hh * SS), (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
    def xy(c):
        X, Y = gpx(c[1], c[0]); return ((X - x0) * S * SS, (Y - y0) * S * SS)
    def polys(g):
        return [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates'] if g['type'] == 'MultiPolygon' else []
    def lines(g):
        return [g['coordinates']] if g['type'] == 'LineString' else g['coordinates'] if g['type'] == 'MultiLineString' else []
    labels = []
    for f in WATER:
        pr, g = f['properties'], f['geometry']
        if pr['class'] in ('swimming_pool',) or pr['subtype'] == 'physical': continue
        for pg in polys(g):
            dr.polygon([xy(c) for c in pg[0]], fill=(150, 196, 230, 255), outline=(64, 128, 190, 255), width=2 * SS)
            for hole in pg[1:]: dr.polygon([xy(c) for c in hole], fill=(0, 0, 0, 0))
        w = {'river': 3.2, 'stream': 1.5}.get(pr['subtype'], 1.2) * SS
        for ln in lines(g):
            dr.line([xy(c) for c in ln], fill=(64, 128, 190, 255), width=max(1, round(w)), joint='curve')
        if pr['name'] and pr['class'] in ('lake', 'reservoir') and polys(g):
            ring = polys(g)[0][0]; cx = sum(c[0] for c in ring) / len(ring); cy = sum(c[1] for c in ring) / len(ring)
            if lon0 <= cx <= lon1 and lat0 <= cy <= lat1: labels.append([pr['name'], round(cy, 5), round(cx, 5)])
    img.paste(lay.resize((ww, hh), Image.LANCZOS), (0, 0), lay.resize((ww, hh), Image.LANCZOS))
    img.save(out, quality=80, optimize=True, progressive=True)
    return {'file': os.path.basename(out), 'z': Z, 's': S, 'x0': x0, 'y0': y0, 'w': ww, 'h': hh,
            'bron': 'Reliëf en hoogtelijnen (50 m) berekend uit AWS Terrain Tiles (SRTM e.a.); water uit Overture Maps / © OpenStreetMap-bijdragers (ODbL)', 'meren': labels}

for d in sorted(os.listdir(A)):
    if not d.startswith('etappe-'): continue
    f = os.path.join(A, d, 'info.json'); i = json.load(open(f))
    pts = [q for v in i['varianten'] for q in v['punten']]
    pins = []
    for o in i['overnachtingen']:
        for h in o.get('online', []):
            c = find(h['naam'])
            h.pop('lat', None); h.pop('lon', None)
            if c: h['lat'], h['lon'] = c; pins.append(c)
    la = [q[0] for q in pts] + [c[0] for c in pins]; lo = [q[1] for q in pts] + [c[1] for c in pins]
    pl, pn = (max(la) - min(la)) * .08 + .004, (max(lo) - min(lo)) * .08 + .005
    i['topo'] = render(min(la) - pl, max(la) + pl, min(lo) - pn, max(lo) + pn, os.path.join(A, d, 'topo.jpg'))
    json.dump(i, open(f, 'w'), ensure_ascii=False)
    print(d, i['topo']['w'], i['topo']['h'], os.path.getsize(os.path.join(A, d, 'topo.jpg')) // 1024, 'KB', len(pins), 'pins')
