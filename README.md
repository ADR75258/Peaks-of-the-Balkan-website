# Peaks of the Balkan 2027 – website

Bron van de app **Peaks of the Balkan 2027**: een installeerbare web-app die offline werkt op Android en iPhone, gehost op GitHub Pages (zoals winkel-app).

- `site/` – de inhoud (zelfde als het Claude-artifact): `index.html`, per etappe `info.json`, GPX en `topo.jpg`, plus paklijst, reisplan, vervoer, border permit, trainingsplan.
- `scripts/mksite.py` – maakt er de PWA van (manifest, iconen, service worker, noindex). GitHub Actions draait dit bij elke push (`.github/workflows/app.yml`).
- Overige scripts: `mkroutes.py` (GPX van guesthouse tot guesthouse op het OSM-padennetwerk), `mktopo.py`/`mkosm.py`/`water.py` (offline-kaarten), `mktraining.py` (trainingsplan), `mkdrive.py` (Google Drive-kopieën).

Lokaal bouwen: `pip install Pillow && python3 scripts/mksite.py site dist`

Werkwijze: pas bestanden in `site/` aan en push naar `main`; GitHub Actions bouwt de app en zet hem op GitHub Pages.

## App installeren
Open de GitHub Pages-link van deze repo (Settings → Pages) en:
- **Android (Chrome):** menu ⋮ → *App installeren* / *Toevoegen aan startscherm*
- **iPhone (Safari):** deelknop → *Zet op beginscherm*

Daarna staat alles (kaarten, etappes, paklijst, reisplan) offline op de gsm. Bij elke push naar `main` bouwt `.github/workflows/app.yml` de app opnieuw; de gsm haalt de nieuwe versie op bij de volgende keer openen met internet.
