# Peaks of the Balkans 2027 – app

Installeerbare offline web-app (PWA) voor de 13e editie van de jaarlijkse wandeltrip, 2–9 september 2027, tegenwijzerzin vanaf Valbona.
Live: https://adr75258.github.io/Peaks-of-the-Balkan-website/ · Productcontext: `PRODUCT.md` · Structuur: `README.md`.

## Regels
- Antwoord en schrijf alle inhoud in het **Nederlands**.
- De app is **informatief voor alle deelnemers** (8–10 personen): geen organisator-to-do's, "vraag na"- of "nog te regelen"-notities in de app.
- Enkel wat geboekt/bevestigd is komt erin (guesthouses, vluchten, taxi/minibus).
- Elke inhoudswijziging moet ook in de kopieën: het Claude-artifact "Peaks of the Balkan" en de alleen-lezen Google Drive-map (zelfde submappen: etappes, Paklijst + Excel, Border permit, Reisplan). Lukt dat niet vanuit deze sessie, meld het dan.
- Werk op een branch en open een PR naar `main`.

## Bouwen en publiceren
- Inhoud staat in `site/` (`index.html`, per pagina een map met `info.json`, GPX, `topo.jpg`).
- Lokaal testen: `pip install -r requirements.txt` en `python scripts/mksite.py site dist`, daarna `python -m http.server -d dist`.
- Merge naar `main` → `.github/workflows/app.yml` bouwt `dist/` en zet het op GitHub Pages. Gsm's halen de nieuwe versie bij de volgende keer openen met internet.
- `dist/`, `scripts/tiles/` en `*.geojson` zitten niet in git.

## Scripts (`scripts/`)
- `mksite.py` – maakt de PWA (manifest, iconen, service worker).
- `mkroutes.py`, `routing/` – GPX van guesthouse tot guesthouse op het OSM-padennetwerk (geojson-data staat niet in git, `routing/fetch.py` haalt ze op).
- `mktopo.py`, `mkosm.py`, `water.py`, `osmfetch.py` – offline-kaarten (`topo.jpg`, `overzicht.jpg`).
- `mktraining.py` (trainingsplan), `mkcal.py`, `mkdrive.py` + `drive_ids.json`/`drive_layout.json` (Google Drive-kopieën).
