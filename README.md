# Peaks of the Balkan 2027 – website

Bron van https://peaks-of-the-balkan-2027.netlify.app (installeerbare, offline PWA).

- `site/` – de inhoud (zelfde als het Claude-artifact): `index.html`, per etappe `info.json`, GPX en `topo.jpg`, plus paklijst, reisplan, vervoer, border permit, trainingsplan.
- `scripts/mksite.py` – maakt er de PWA van (manifest, iconen, service worker, noindex). Netlify draait dit bij elke push (`netlify.toml`).
- Overige scripts: `mktopo.py`/`mkosm.py`/`water.py` (kaarten), `mktraining.py` (trainingsplan), `mkdrive.py` (Google Drive-kopieën).

Lokaal bouwen: `pip install Pillow && python3 scripts/mksite.py site dist`

Werkwijze: pas bestanden in `site/` aan en push naar `main`; Netlify bouwt en publiceert dan automatisch.
