# Peaks of the Balkans 2027 – app

Installeerbare offline web-app (PWA) voor de 13e editie van de jaarlijkse wandeltrip, 2–9 september 2027, tegenwijzerzin vanaf Valbona.
Live: https://adr75258.github.io/Peaks-of-the-Balkan-website/ · Productcontext: `PRODUCT.md` · Structuur: `README.md`.

## Regels
- Antwoord en schrijf alle inhoud in het **Nederlands**.
- De app is **informatief voor alle deelnemers** (8–10 personen): geen organisator-to-do's, "vraag na"- of "nog te regelen"-notities in de app.
- Enkel wat geboekt/bevestigd is komt erin (guesthouses, vluchten, taxi/minibus).
- Elke inhoudswijziging gaat in dezelfde sessie ook naar het artifact en de Drive-map: volg **Sync na elke wijziging** hieronder. Sla die stap nooit over.
- Werk op een branch en open een PR naar `main`.

## Sync na elke wijziging (verplicht)
Doe dit na elke wijziging in `site/`, in dezelfde sessie, en meld in je antwoord wat gesynchroniseerd is.
1. **Artifact** "Peaks of the Balkan" (slug `6cnbDydoQmYt3ocHZozK7q`, https://claude.ai/artifact/6cnbDydoQmYt3ocHZozK7q): het artifact is een kopie van `site/`. Haal de versie op met `list_files` (claude-artifacts-connector) en publiceer de gewijzigde bestanden met `publish_files` (`as` = pad binnen `site/`, bv. `etappe-4-milishevc-babino-polje/info.json`; `base_version` uit `list_files`).
2. **Google Drive-map** (root `1O695P37HH2hyV6nQiVZIPaGL6z7L7e6e`, mappen en bestand-ids in `scripts/drive_layout.json`, GPX-ids in `scripts/drive_ids.json`):
   - `pip install openpyxl` en `python scripts/mkdrive.py site /tmp/drive-out` maakt de etappe-docs, border permit-doc en de paklijst-Excel opnieuw.
   - Vervang alleen wat veranderde. De Drive-connector kan geen inhoud overschrijven: maak het nieuwe bestand in de juiste map (HTML als Google Doc, met dezelfde naam als het oude), zet het oude in de prullenbak, en zet het nieuwe id in `drive_layout.json` / `drive_ids.json`. Bij een nieuwe GPX ook de `drive`-link in `info.json`.
   - Reisplan-doc en trainingsplan worden niet door `mkdrive.py` gemaakt: pas die bij een wijziging met de hand aan.
   - Commit de nieuwe ids mee in dezelfde PR.
3. Is de claude-artifacts- of Google Drive-connector niet beschikbaar in de sessie, zeg dat dan duidelijk; de app (GitHub Pages) wordt wel bijgewerkt.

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
