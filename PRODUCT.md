# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
- **Organiser (one person, Arsene):** plans the trip and is the only one who decides and edits the content.
- **Fellow travellers (8–10 experienced, fit Belgian hikers):** read-only. They use the app to know where they sleep, how they get there, which route to walk and which GPX to load.
- Language: Dutch.

## Product Purpose
The planning and information hub for the 13th edition of the group's annual hiking trip: Peaks of the Balkans, Thu 2 – Fri 10 Sep 2027, counterclockwise from Valbona (Valbona–Cerem–Doberdol–Milishevc–Babino Polje–Plav–Vusanje). Mainly used to plan the trip; also the single place where travellers find accommodation, transport, GPX files and the walks. Success: nobody in the group has to ask the organiser where to go, how, or with which file.

## Positioning
Made by and for this one group: their own stages, their own three GPX variants per stage (official, bad-weather shortcut, panoramic/least asphalt), their own bookings, packing list and permit steps, in their own language and with their own jokes. A generic trail site cannot offer that.

## Operating Context
- Read mostly at home before the trip, on phones and laptops; also consulted during the trip.
- Installable PWA on GitHub Pages (https://adr75258.github.io/Peaks-of-the-Balkan-website/), built from `site/` by `scripts/mksite.py` on push to `main`.
- Mirrored in a Claude artifact and a read-only Google Drive folder; content changes must be kept in sync there.
- Hiking apps the GPX files are loaded into live outside this product.

## Capabilities and Constraints
- Pages: start page, stage map, six stage pages (stats, route description, three GPX variants, topo map), reisplan, vervoer, paklijst, border permit, trainingsplan, Albanië background.
- Static site: no accounts, no input from travellers, no backend.
- Working offline is nice to have, not a requirement.
- No guide, no tent, no luggage transport: guesthouses with half board and packed lunch, private group rooms.

## Brand Commitments
- Name "Peaks of the Balkans", 13th edition, 2027; hexagon logo (`site/logo.png`).
- Humour is welcome (e.g. the organisers' joke review).
- Colours and other visual choices are open to change; the organiser welcomes suggestions.

## Evidence on Hand
- Real content in `site/*/info.json`, GPX files, topo maps, 8 credited Wikimedia Commons photos in `site/fotos/`, AllTrails score summary.
- No real testimonials from the group beyond the labelled joke review; do not invent any.

## Product Principles
1. The organiser's plan is the source of truth; travellers only need to find it fast.
2. Practical answers first: where we sleep, how we get there, which GPX.
3. Personal and a little funny, never at the cost of clarity.
4. Every change reaches all copies: app, artifact and Drive.
