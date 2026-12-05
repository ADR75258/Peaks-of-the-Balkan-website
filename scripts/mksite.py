# Turns the artifact folder into a standalone, installable, offline-capable website (PWA): mksite.py <artifact dir> <out dir>
import os, sys, shutil, json, hashlib, re
from PIL import Image, ImageDraw
A, O = sys.argv[1], sys.argv[2]
shutil.rmtree(O, ignore_errors=True); shutil.copytree(A, O)
open(f'{O}/netlify.toml', 'w').write('[build]\n  publish = "."\n')  # static site, no build step
def icon(n, pad):
    im = Image.new('RGB', (n, n), (31, 90, 67)); d = ImageDraw.Draw(im); s = n / 512
    d.polygon([(60*s+pad, 400*s), (200*s, 150*s+pad), (270*s, 260*s), (330*s, 180*s+pad), (452*s-pad, 400*s)], fill=(251, 250, 246))
    d.polygon([(200*s, 150*s+pad), (235*s, 212*s), (170*s, 205*s)], fill=(210, 43, 43))
    return im
icon(192, 0).save(f'{O}/icon-192.png'); icon(512, 0).save(f'{O}/icon-512.png'); icon(512, 40).save(f'{O}/icon-maskable.png'); icon(180, 0).save(f'{O}/apple-touch-icon.png')
json.dump({'name': 'Peaks of the Balkan 2027', 'short_name': 'Peaks', 'lang': 'nl', 'start_url': './', 'scope': './', 'display': 'standalone',
           'background_color': '#fbfaf6', 'theme_color': '#1f5a43',
           'icons': [{'src': 'icon-192.png', 'sizes': '192x192', 'type': 'image/png'}, {'src': 'icon-512.png', 'sizes': '512x512', 'type': 'image/png'},
                     {'src': 'icon-maskable.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}]}, open(f'{O}/manifest.webmanifest', 'w'), ensure_ascii=False)
files = sorted(os.path.relpath(os.path.join(r, f), O) for r, _, fs in os.walk(O) for f in fs)
ver = hashlib.sha256(b''.join(open(os.path.join(O, f), 'rb').read() for f in files)).hexdigest()[:12]
open(f'{O}/sw.js', 'w').write(f"""// Offline cache: every file of the site is stored on install; a new version replaces the old cache.
const C='pob-{ver}',FILES={json.dumps(['./'] + files)};
self.addEventListener('install',e=>e.waitUntil(caches.open(C).then(c=>c.addAll(FILES)).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(caches.keys().then(ks=>Promise.all(ks.filter(k=>k!==C).map(k=>caches.delete(k)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{{const r=e.request;if(r.method!=='GET')return;const u=new URL(r.url);
  if(u.origin===location.origin)e.respondWith(caches.match(r,{{ignoreSearch:true}}).then(h=>h||fetch(r)));
  else if(/fonts\\.(googleapis|gstatic)\\.com$/.test(u.hostname))e.respondWith(caches.open(C).then(c=>c.match(r).then(h=>h||fetch(r).then(n=>{{c.put(r,n.clone());return n}}))));}});
""")
p = f'{O}/index.html'; s = open(p).read()
head = ('<meta name="robots" content="noindex"><link rel="manifest" href="manifest.webmanifest"><meta name="theme-color" content="#1f5a43">'
        '<link rel="apple-touch-icon" href="apple-touch-icon.png"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Peaks">'
        "<script>if('serviceWorker' in navigator)addEventListener('load',()=>navigator.serviceWorker.register('sw.js'))</script>")
s, n = re.subn(r'(<meta charset[^>]*>)', lambda m: m[1] + head, s, count=1, flags=re.I); assert n == 1
open(p, 'w').write(s)
print(len(files), 'files cached, version', ver)
