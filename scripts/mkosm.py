# OpenStreetMap-style basemap per stage: land cover, hillshade, contours, water, buildings, roads and paths
# (OSM data via Overture Maps), drawn into <stage>/topo.jpg. Reuses mktopo.py's DEM and projection helpers.
import json, os, sys, math
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.argv = [sys.argv[0], sys.argv[1]]
import importlib.util
spec = importlib.util.spec_from_file_location('mt', os.path.join(HERE, 'mktopo.py'))
src = open(os.path.join(HERE, 'mktopo.py')).read().split("for d in sorted(os.listdir(A)):")[0]
mt = {'__file__': os.path.join(HERE, 'mktopo.py')}; exec(compile(src, 'mktopo', 'exec'), mt)
gpx, tile, Z, S, A = mt['gpx'], mt['tile'], mt['Z'], mt['S'], sys.argv[1]
load = lambda n: json.load(open(os.path.join(HERE, f'osm_{n}.geojson')))['features'] if os.path.exists(os.path.join(HERE, f'osm_{n}.geojson')) else []
WATER, SEG, LC, LU, BLD, DIV = (json.load(open(os.path.join(HERE, 'water.geojson')))['features'], load('segment'), load('land_cover'), load('land_use'), load('building'), load('division'))

LCCOL = {'forest': (173, 209, 158), 'shrub': (200, 215, 171), 'grass': (205, 235, 176), 'crop': (238, 240, 213), 'barren': (234, 226, 214),
         'snow': (230, 240, 242), 'wetland': (190, 225, 215), 'moss': (210, 225, 190), 'urban': (224, 223, 223), 'mangrove': (173, 209, 158)}
LUCOL = {'residential': (224, 223, 223), 'farmyard': (238, 213, 179), 'meadow': (205, 235, 176), 'forest': (173, 209, 158), 'cemetery': (170, 203, 175),
         'grass': (205, 235, 176), 'farmland': (238, 240, 213), 'orchard': (174, 223, 163), 'scrub': (200, 215, 171), 'heath': (214, 217, 159),
         'bare_rock': (225, 220, 212), 'scree': (232, 226, 216), 'rock': (225, 220, 212), 'glacier': (221, 236, 236)}
# (casing colour, casing width, fill colour, fill width, dash) per road class, drawn in this order
ROADS = [('track', None, 0, (153, 102, 0), 1.6, (6, 3)), ('path', None, 0, (214, 64, 52), 1.9, (3, 2)), ('footway', None, 0, (214, 64, 52), 1.9, (3, 2)),
         ('steps', None, 0, (250, 128, 114), 2.0, (2, 2)), ('cycleway', None, 0, (0, 0, 255), 1.2, (4, 3)), ('bridleway', None, 0, (0, 128, 0), 1.2, (4, 3)),
         ('service', (187, 187, 187), 3.0, (255, 255, 255), 2.0, None), ('residential', (187, 187, 187), 4.2, (255, 255, 255), 3.0, None),
         ('living_street', (187, 187, 187), 4.2, (237, 237, 237), 3.0, None), ('unclassified', (187, 187, 187), 4.2, (255, 255, 255), 3.0, None),
         ('tertiary', (140, 140, 140), 5.4, (255, 255, 255), 4.0, None), ('secondary', (160, 150, 80), 6.0, (247, 250, 191), 4.6, None),
         ('primary', (170, 120, 60), 6.6, (252, 214, 164), 5.2, None), ('trunk', (170, 100, 70), 7.0, (249, 178, 156), 5.6, None)]

def dashed(dr, pts, col, w, dash):
    if not dash: dr.line(pts, fill=col, width=w, joint='curve'); return
    on, off = dash[0] * w, dash[1] * w; acc, draw_on = 0.0, True
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0); t = 0.0
        while t < L:
            seg = min((on if draw_on else off) - acc, L - t)
            if draw_on: dr.line([(x0 + (x1 - x0) * t / L, y0 + (y1 - y0) * t / L), (x0 + (x1 - x0) * (t + seg) / L, y0 + (y1 - y0) * (t + seg) / L)], fill=col, width=w)
            t += seg; acc += seg
            if acc >= (on if draw_on else off) - 1e-9: acc, draw_on = 0.0, not draw_on

def render(meta, out):
    x0, y0, W, H = meta['x0'], meta['y0'], meta['w'], meta['h']
    # DEM over the same pixel window
    tx0, ty0, tx1, ty1 = int(x0 // 256), int(y0 // 256), int((x0 + W / S) // 256), int((y0 + H / S) // 256)
    dem = np.vstack([np.hstack([tile(tx, ty) for tx in range(tx0, tx1 + 1)]) for ty in range(ty0, ty1 + 1)])
    cx0, cy0 = int(x0) - tx0 * 256, int(y0) - ty0 * 256
    dem = dem[cy0:cy0 + math.ceil(H / S) + 1, cx0:cx0 + math.ceil(W / S) + 1]
    e = np.asarray(Image.fromarray(dem.astype(np.float32), 'F').resize((round(dem.shape[1] * S), round(dem.shape[0] * S)), Image.BICUBIC), dtype=np.float64)[:H, :W]
    k = np.exp(-0.5 * (np.arange(-9, 10) / 3.0) ** 2); k /= k.sum()
    e = np.apply_along_axis(lambda r: np.convolve(np.pad(r, 9, mode='edge'), k, 'valid'), 1, e)
    e = np.apply_along_axis(lambda c: np.convolve(np.pad(c, 9, mode='edge'), k, 'valid'), 0, e)
    lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (y0 + H / S / 2) / (256 * 2 ** Z)))))
    px = 156543.03 * math.cos(math.radians(lat)) / 2 ** Z / S
    gy, gx = np.gradient(e, px); slope = np.arctan(np.hypot(gx, gy)); asp = np.arctan2(-gx, gy)
    shade = np.clip(np.sin(math.radians(45)) * np.cos(slope) + np.cos(math.radians(45)) * np.sin(slope) * np.cos(math.radians(315) - asp - math.pi / 2), 0, 1)
    SS = 2
    def xy(c):
        X, Y = gpx(c[1], c[0]); return ((X - x0) * S * SS, (Y - y0) * S * SS)
    polys = lambda g: [g['coordinates']] if g['type'] == 'Polygon' else g['coordinates'] if g['type'] == 'MultiPolygon' else []
    lines = lambda g: [g['coordinates']] if g['type'] == 'LineString' else g['coordinates'] if g['type'] == 'MultiLineString' else []
    base = Image.new('RGB', (W * SS, H * SS), (242, 239, 233)); dr = ImageDraw.Draw(base)
    for f in LC:
        col = LCCOL.get(f['properties']['subtype'])
        if col:
            for pg in polys(f['geometry']): dr.polygon([xy(c) for c in pg[0]], fill=col)
    for f in LU:
        col = LUCOL.get(f['properties']['class']) or LUCOL.get(f['properties']['subtype'])
        if col:
            for pg in polys(f['geometry']): dr.polygon([xy(c) for c in pg[0]], fill=col)
    base = np.asarray(base.resize((W, H), Image.LANCZOS), dtype=np.float64)
    rgb = base * (0.62 + 0.48 * shade[..., None])
    gpix = np.hypot(*np.gradient(e)) + 1e-6
    for step, a, w in ((50, .22, .7), (250, .45, 1.1)):
        d = np.abs(e / step - np.round(e / step)) * step / gpix
        al = (np.clip(1 - (d - w / 2), 0, 1) * a)[..., None]
        rgb = rgb * (1 - al) + np.array([150, 110, 70]) * al
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    lay = Image.new('RGBA', (W * SS, H * SS), (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
    for f in WATER:
        pr, g = f['properties'], f['geometry']
        if pr['class'] == 'swimming_pool' or pr['subtype'] == 'physical': continue
        for pg in polys(g): dr.polygon([xy(c) for c in pg[0]], fill=(170, 211, 223, 255), outline=(90, 150, 200, 255), width=SS)
        w = {'river': 3.2, 'stream': 1.5}.get(pr['subtype'], 1.2) * SS
        for ln in lines(g): dr.line([xy(c) for c in ln], fill=(110, 160, 210, 255), width=max(1, round(w)), joint='curve')
    for f in BLD:
        for pg in polys(f['geometry']): dr.polygon([xy(c) for c in pg[0]], fill=(217, 208, 201, 255), outline=(176, 160, 148, 255))
    byc = {}
    for f in SEG:
        if f['properties']['subtype'] == 'road': byc.setdefault(f['properties']['class'], []).append(f['geometry'])
    for cls, cc, cw, fc, fw, dash in ROADS:  # casings first, then fills, per class
        for g in byc.get(cls, []):
            for ln in lines(g):
                pts = [xy(c) for c in ln]
                if cc: dr.line(pts, fill=cc + (255,), width=round(cw * SS), joint='curve')
        for g in byc.get(cls, []):
            for ln in lines(g): dashed(dr, [xy(c) for c in ln], fc + (255,), round(fw * SS), dash)
    lay = lay.resize((W, H), Image.LANCZOS)
    img.paste(lay, (0, 0), lay)
    img.save(out, quality=82, optimize=True, progressive=True)

for d in sorted(os.listdir(A)):
    if not d.startswith('etappe-'): continue
    f = os.path.join(A, d, 'info.json'); i = json.load(open(f)); T = i['topo']
    render(T, os.path.join(A, d, 'topo.jpg'))
    n0 = 256 * 2 ** Z
    lon0, lon1 = T['x0'] / n0 * 360 - 180, (T['x0'] + T['w'] / S) / n0 * 360 - 180
    la = lambda y: math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / n0))))
    lat1, lat0 = la(T['y0']), la(T['y0'] + T['h'] / S)
    T['plaatsen'] = [[p['properties']['name'], round(p['geometry']['coordinates'][1], 5), round(p['geometry']['coordinates'][0], 5)]
                     for p in DIV if p['geometry']['type'] == 'Point' and p['properties']['name'] and p['properties']['subtype'] in ('locality', 'neighborhood', 'microhood')
                     and lon0 <= p['geometry']['coordinates'][0] <= lon1 and lat0 <= p['geometry']['coordinates'][1] <= lat1]
    T['bron'] = 'Kaart: © OpenStreetMap-bijdragers (ODbL), via Overture Maps; bodembedekking ESA WorldCover; reliëf en hoogtelijnen uit AWS Terrain Tiles'
    json.dump(i, open(f, 'w'), ensure_ascii=False)
    print(d, os.path.getsize(os.path.join(A, d, 'topo.jpg')) // 1024, 'KB', len(T['plaatsen']), 'plaatsen')

# overview basemap for the home map, coarser
if os.environ.get('OVERVIEW', '1') == '1':
    S = 1.2
    lon0, lat0, lon1, lat1 = 19.79, 42.37, 20.31, 42.73
    X0, Y0 = gpx(lat1, lon0); X1, Y1 = gpx(lat0, lon1)
    meta = {'x0': X0, 'y0': Y0, 'w': int((X1 - X0) * S), 'h': int((Y1 - Y0) * S)}
    render(meta, os.path.join(A, 'overzicht.jpg'))
    json.dump({'file': 'overzicht.jpg', 'lon0': lon0, 'lon1': lon1, 'lat0': lat0, 'lat1': lat1}, open(os.path.join(A, 'overzicht.json'), 'w'))
    print('overzicht', meta['w'], meta['h'], os.path.getsize(os.path.join(A, 'overzicht.jpg')) // 1024, 'KB')
