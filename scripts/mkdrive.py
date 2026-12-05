# Builds the Drive copies of the artifact content: one HTML doc per stage, the border permit doc, and paklijst.xlsx.
import json, os, sys, html
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation
A, O = sys.argv[1], sys.argv[2]; os.makedirs(O, exist_ok=True)
e = lambda s: html.escape(str(s))
ul = lambda xs: '<ul>' + ''.join(f'<li>{e(x)}</li>' for x in xs) + '</ul>'
def page(t, body): return f'<html><head><meta charset="utf-8"><title>{e(t)}</title></head><body><h1>{e(t)}</h1>{body}</body></html>'
for d in sorted(os.listdir(A)):
    if not d.startswith('etappe-'): continue
    i = json.load(open(f'{A}/{d}/info.json'))
    b = f'<p><b>{e(i["datum"])} · {e(i["land"])}</b><br>Officieel: {e(i["gepubliceerd"])}</p><p>{e(i["intro"])}</p><h2>GPX-varianten</h2><ul>'
    b += ''.join(f'<li><a href="{e(v["drive"])}">{e(v["naam"])}</a>: {e(v["anders"])} · asfalt {e(v["asfalt"])}</li>' for v in i['varianten']) + '</ul>'
    for k, t in (('zien', 'Wat je ziet'), ('nietMissen', 'Niet missen'), ('opletten', 'Opletten')): b += f'<h2>{t}</h2>' + ul(i[k])
    b += '<h2>Overnachting</h2>'
    for o in i['overnachtingen']:
        b += f'<h3>{e(o["nacht"])} · {e(o["plaats"])}</h3><p>Opties: {e(", ".join(o["opties"]))}<br>Kamers: {e(o["kamers"])}<br>Prijs: {e(o["prijs"])}<br>Boeken: {e(o["boeken"])}</p>'
        if o.get('online'): b += '<ul>' + ''.join(f'<li><a href="{e(h["link"])}">{e(h["naam"])}</a> ({e(h["bron"])}, score {e(h["score"])}){" · " + e(h["extra"]) if h.get("extra") else ""}</li>' for h in o['online']) + '</ul>'
    open(f'{O}/etappe-{i["nr"]}.html', 'w').write(page(f'Etappe {i["nr"]} · {i["titel"]}', b))
p = json.load(open(f'{A}/border-permit/info.json'))
b = f'<p>{e(p["intro"])}</p><p><b>{e(p["deadline"])}</b></p><h2>Links</h2>' + ''.join(f'<h3>{e(l["soort"])}: <a href="{e(l["url"])}">{e(l["naam"])}</a></h3><p>{e(l["tekst"])}</p>' for l in p['links'])
b += ''.join(f'<h2>{e(k)}</h2><p>{e(v)}</p>' for k, v in p['punten']) + '<h2>Bronnen</h2><ul>' + ''.join(f'<li><a href="{e(u)}">{e(n)}</a></li>' for n, u in p['bronnen']) + '</ul>'
open(f'{O}/border-permit.html', 'w').write(page('Border permit', b))
k = json.load(open(f'{A}/paklijst/info.json'))
wb = Workbook(); ws = wb.active; ws.title = 'Paklijst'
ws.append(['Peaks of the Balkans 2027 – paklijst']); ws['A1'].font = Font(bold=True, size=14)
ws.append([k['intro']]); ws.append([])
ws.append(['Ingepakt', 'Categorie', 'Item', 'Tip'])
for c in ws[4]: c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='2F5D50')
dv = DataValidation(type='list', formula1='"ja,nee"', allow_blank=True); ws.add_data_validation(dv)
for c in k['categorieen']:
    for it in c['items']:
        ws.append(['nee', c['naam'], it['naam'], it.get('tip', '')]); dv.add(f'A{ws.max_row}')
for col, w in zip('ABCD', (11, 30, 48, 70)): ws.column_dimensions[col].width = w
for r in ws.iter_rows(min_row=5):
    for c in r: c.alignment = Alignment(wrap_text=True, vertical='top')
ws.freeze_panes = 'A5'; ws.auto_filter.ref = f'A4:D{ws.max_row}'
wb.save(f'{O}/Paklijst Peaks of the Balkans.xlsx')
n = sum(len(c['items']) for c in k['categorieen']); assert ws.max_row - 4 == n, (ws.max_row, n)
print(sorted(os.listdir(O)), n, 'items')
