# Peaks of the Balkan 2027 – website

Bron van https://peaks-of-the-balkan-2027.netlify.app (installeerbare, offline PWA).

- `site/` – de inhoud (zelfde als het Claude-artifact): `index.html`, per etappe `info.json`, GPX en `topo.jpg`, plus paklijst, reisplan, vervoer, border permit, trainingsplan.
- `scripts/mksite.py` – maakt er de PWA van (manifest, iconen, service worker, noindex). Netlify draait dit bij elke push (`netlify.toml`).
- Overige scripts: `mktopo.py`/`mkosm.py`/`water.py` (kaarten), `mktraining.py` (trainingsplan), `mkdrive.py` (Google Drive-kopieën).

Lokaal bouwen: `pip install Pillow && python3 scripts/mksite.py site dist`

Werkwijze: pas bestanden in `site/` aan en push naar `main`; Netlify bouwt en publiceert dan automatisch.

## App (Android + iOS)

`app/` verpakt exact dezelfde site als app met [Capacitor](https://capacitorjs.com): dezelfde pagina's, kaarten, GPX-links en paklijst, en alles werkt offline omdat de bestanden in de app zitten.

- Bij elke push naar `main` bouwt GitHub Actions (`.github/workflows/app.yml`) uit `site/` zowel de website-build als de apps, en zet ze in de release **app** (Releases → app): `Peaks-of-the-Balkan.apk` en `Peaks-of-the-Balkan-unsigned.ipa`. Website en app blijven zo altijd gelijk: pas alleen `site/` aan.
- **Android:** download de APK op de telefoon en open hem (sta "installeren uit onbekende bronnen" toe). Een nieuwe versie installeert over de vorige heen.
- **iPhone:** Apple laat alleen ondertekende apps toe. Ofwel onderteken de `.ipa` met je eigen Apple ID via Sideloadly/AltStore (gratis, 7 dagen geldig), ofwel verspreid via TestFlight met een Apple Developer-account (99 USD/jaar). De website zelf is ook installeerbaar: Safari → Deel → Zet op beginscherm.
- Lokaal: `cd app && npm ci && npx cap add android && npx cap open android` (Node 24, JDK 21, Android Studio; iOS: Xcode op een Mac).
