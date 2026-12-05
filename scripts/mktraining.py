# Week-by-week training plan, 1 Jan – 1 Sep 2027, written to <artifact>/trainingsplan/info.json
import json, sys, datetime as dt
M = ['jan', 'feb', 'mrt', 'apr', 'mei', 'jun', 'jul', 'aug', 'sep']
d = lambda x: f'{x.day} {M[x.month - 1]}'
FASES = [  # (name, first week, last week, goal)
    ('Basis', 1, 9, 'Gewoonte opbouwen: elke week wandelen, rustige cardio en twee keer kracht.'),
    ('Opbouw', 10, 17, 'Langer wandelen met een lichte rugzak, de eerste hoogtemeters en intervallen.'),
    ('Specifiek', 18, 26, 'Etappes nabootsen: 20 km en meer met 1.000 hoogtemeters, twee dagen na elkaar.'),
    ('Piek', 27, 33, 'Meerdaagse tochten met volle rugzak; kracht op onderhoud.'),
    ('Afbouw', 34, 35, 'Minder volume zodat je fris vertrekt; blijf wel bewegen.')]
KRACHT = {
    'A': ['Squats (lichaamsgewicht → met gewicht)', 'Lunges voorwaarts en achterwaarts', 'Step-ups op een bank of trap', 'Kuitheffen op één been', 'Glute bridge', 'Plank en zijplank', 'Bird dog'],
    'B': ['Goblet squat of back squat', 'Roemeense deadlift', 'Step-ups met rugzak (8–10 kg)', 'Step-downs: traag naar beneden van een verhoging (sterk voor de afdalingen)', 'Bulgarian split squat', 'Kuitheffen met gewicht', 'Plank met beentil, Pallof press'],
    'C': ['Squat of split squat, zwaar maar weinig herhalingen', 'Step-downs met rugzak', 'Eén-been-deadlift', 'Kuitheffen', 'Core: plank, zijplank, dead bug']}
weeks, start = [], dt.date(2026, 12, 28)
for w in range(1, 36):
    a = start + dt.timedelta(weeks=w - 1); b = a + dt.timedelta(days=6)
    if w == 1: a = dt.date(2027, 1, 1)
    if w == 35: b = dt.date(2027, 9, 1)
    fase = next(f for f in FASES if f[1] <= w <= f[2])[0]
    deload = w in (4, 8, 12, 16, 19, 24, 28, 32)  # 19 not 20: Pentecost weekend is a 3-day hike
    if fase == 'Basis':
        km = 10 + (w - 1) * 0.75; hm = 150 + (w - 1) * 40; zak = 'dagrugzak (3–5 kg)'
        cardio = [f'Zone 2: {45 + w * 3} min fietsen of {30 + w * 2} min lopen', 'Vrij: zwemmen, fietsen of een extra wandeling van 1 u']
        kr = '2× schema A (30–40 min)'
    elif fase == 'Opbouw':
        km = 15 + (w - 10) * 0.8; hm = 400 + (w - 10) * 60; zak = 'rugzak 6–8 kg'
        cardio = [f'Zone 2: {90 + (w - 10) * 8} min fietsen of {50 + (w - 10) * 3} min lopen', '1× intervallen: 6×3 min stevig bergop of op de fiets, 2 min rustig ertussen']
        kr = '2× schema B (40–45 min)'
    elif fase == 'Specifiek':
        km = 20 + (w - 18) * 0.6; hm = 800 + (w - 18) * 50; zak = 'rugzak 8–10 kg'
        cardio = [f'Zone 2: {120 + (w - 18) * 8} min fietsen of 60–75 min lopen', '1× intervallen: 5×5 min bergop of trappen, 2 min rustig']
        kr = '2× schema B'
    elif fase == 'Piek':
        km = 22 + (w - 27) * 0.5; hm = 1100 + (w - 27) * 30; zak = 'volle rugzak zoals op de trip'
        cardio = ['Zone 2: 2–3 u fietsen of 75 min lopen', '1× korte intervallen: 8×1 min snel, 1 min rustig']
        kr = '1–2× schema C (30 min)'
    else:
        km = 14 if w == 34 else 8; hm = 500 if w == 34 else 200; zak = 'volle rugzak, alles al ingepakt' if w == 34 else 'lichte dagrugzak'
        cardio = ['Zone 2: 60 min rustig fietsen of 30 min lopen', 'Eén korte, vlotte sessie om scherp te blijven'] if w == 34 else ['Twee keer 30 min rustig bewegen; vertrek op do 2 sep']
        kr = '1× schema C, licht' if w == 34 else 'geen kracht meer'
    if deload: km, hm = km * 0.7, hm * 0.7
    km = round(km); hm = f'{int(round(hm, -1)):,}'.replace(',', '.')
    wand = f'{km} km, +{hm} m, {zak}'
    if fase in ('Specifiek', 'Piek') and not deload: wand = f'Za {km} km, +{hm} m · zo {round(km * 0.7)} km ({zak})'
    tip = 'Rustweek: minder volume, herstel.' if deload else ''
    extra = {1: 'Kick-off: plan een eerste groepswandeling in het weekend.',
             7: 'Test je wandelschoenen op een lange tocht; nieuwe schoenen nu inlopen.',
             12: 'Eerste tocht in de Ardennen of de Hoge Venen voor echte hoogtemeters.',
             20: 'Pinksterweekend 15–17 mei: 3 dagen achter elkaar wandelen in de Ardennen of Eifel.',
             24: 'Draag de rugzak die je meeneemt en test de paklijst.',
             30: 'Nationale feestdag wo 21 juli: generale repetitie van 3–4 dagen in de Vogezen of de Alpen, met volle rugzak.',
             33: 'Laatste lange tocht; daarna niets nieuws meer proberen.',
             35: 'Vertrek do 2 sep. Rust, slaap goed en drink genoeg.'}.get(w, '')
    weeks.append({'nr': w, 'van': d(a), 'tot': d(b), 'fase': fase, 'wandeling': wand, 'cardio': cardio, 'kracht': kr, 'tip': ' '.join(x for x in (tip, extra) if x)})
info = {'titel': 'Trainingsplan', 'versie': 1,
        'intro': 'Van vr 1 januari tot het vertrek op do 2 september 2027: 35 weken. Elke week één lange wandeling in het weekend, twee keer cardio (fietsen of lopen) en kracht. Elke vierde week is een rustweek. De zwaarste etappe is 20,8 km en de grootste klim +1.215 m; tegen juni loop je dat twee dagen na elkaar.',
        'doel': [['Langste etappe', '20,8 km (Babino Polje – Plav)'], ['Meeste klimmen', '+1.215 m (Valbona – Çerem)'], ['Hele trail', '±102 km, +9.400 m in 6 dagen'], ['Rugzak', 'alles zelf dragen, 6 dagen']],
        'fases': [{'naam': f[0], 'weken': f'week {f[1]}–{f[2]}', 'doel': f[3]} for f in FASES],
        'kracht': [{'schema': k, 'oefeningen': v} for k, v in KRACHT.items()],
        'krachtUitleg': 'Schema A: 3 reeksen van 12–15 herhalingen. Schema B: 3–4 reeksen van 8–10, zwaarder. Schema C: 2–3 reeksen van 6–8. Thuis kan met een rugzak vol flessen water.',
        'tips': ['Zone 2 = rustig tempo waarbij je nog volzinnen kan praten.', 'Woon je in Vlaanderen: trappen, een brug of een terril (zoals in Genk of Beringen) helpen voor hoogtemeters tussen de Ardennen-tochten door.', 'Bij pijn of een blessure: een week minder doen, niet doorduwen.', 'Plan de lange wandelingen samen met de groep; dan test je meteen tempo en pauzes.'],
        'weken': weeks}
json.dump(info, open(sys.argv[1], 'w'), ensure_ascii=False, indent=1)
assert len(weeks) == 35 and weeks[-1]['tot'] == '1 sep' and weeks[0]['van'] == '1 jan'
for x in weeks[::4]: print(x['nr'], x['van'], x['tot'], x['fase'], x['wandeling'])
