# Month-calendar xlsx of the training plan for Drive (same day pattern as cal() in site/index.html): mkcal.py <site dir> <out.xlsx>
import json, sys, re, datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
S = sys.argv[1]; T = json.load(open(f'{S}/trainingsplan/info.json')); W = T['weken']
ET = [json.load(open(f'{S}/{d}/info.json'))['titel'] for d in ['etappe-1-valbona-cerem', 'etappe-2-cerem-doberdol', 'etappe-3-doberdol-milishevc', 'etappe-4-milishevc-babino-polje', 'etappe-5-babino-polje-plav', 'etappe-6-plav-vusanje']]
D = dt.date
def wk(d): return W[0] if d < D(2027, 1, 4) else W[min(len(W) - 1, 1 + (d - D(2027, 1, 4)).days // 7)]
def acts(d):
    if d == D(2027, 9, 1): return [('r', 'Rust en inpakken')]
    if d == D(2027, 9, 2): return [('w', 'Vertrek naar Tirana / Valbona')]
    if D(2027, 9, 3) <= d <= D(2027, 9, 8): n = d.day - 2; return [('w', f'Etappe {n}: {ET[n-1]}')]
    if d > D(2027, 9, 8): return []
    w = wk(d); k = w['kracht']; day = d.weekday(); a = []
    za, _, zo = w['wandeling'].removeprefix('Za ').partition(' · zo ')
    if day == 0 and not k.startswith('geen'): a.append(('k', 'Kracht: ' + k))
    if day == 1: a.append(('c', 'Cardio: ' + w['cardio'][0]))
    if day == 2 and re.match(r'(2|1–2)×', k): a.append(('k', 'Kracht: ' + k))
    if day == 3 and len(w['cardio']) > 1: a.append(('c', 'Cardio: ' + w['cardio'][1]))
    if day == 5: a.append(('w', 'Wandeling: ' + za))
    if day == 6 and zo: a.append(('w', 'Wandeling: ' + zo))
    return a
assert acts(D(2027, 3, 27)) == [('w', 'Wandeling: 17 km, +580 m, rugzak 6–8 kg')], acts(D(2027, 3, 27))
FILL = {'w': 'F8D0D0', 'c': 'D9D9D9', 'k': 'F6E1E0', 'r': 'EEEEEE'}
MN = ['Januari', 'Februari', 'Maart', 'April', 'Mei', 'Juni', 'Juli', 'Augustus', 'September']
wb = Workbook(); wb.remove(wb.active); thin = Side(style='thin', color='BBBBBB')
for m, mn in enumerate(MN, 1):
    ws = wb.create_sheet(mn); ws['A1'] = f'{mn} 2027 – trainingsplan Peaks of the Balkans'; ws['A1'].font = Font(bold=True, size=14)
    for c, h in enumerate(['Ma', 'Di', 'Wo', 'Do', 'Vr', 'Za', 'Zo'], 1):
        x = ws.cell(2, c, h); x.font = Font(bold=True, color='FFFFFF'); x.fill = PatternFill('solid', fgColor='111111'); ws.column_dimensions[chr(64 + c)].width = 24
    d, r = D(2027, m, 1), 3
    while d.month == m:
        a = acts(d); x = ws.cell(r, d.weekday() + 1, f'{d.day}' + (f'  (week {wk(d)["nr"]})' if d <= D(2027, 9, 1) and d.weekday() == 0 else '') + ''.join('\n' + t for _, t in a))
        x.alignment = Alignment(wrap_text=True, vertical='top'); x.border = Border(thin, thin, thin, thin)
        if a: x.fill = PatternFill('solid', fgColor=FILL[a[0][0]])
        if d.weekday() == 6: ws.row_dimensions[r].height = 75; r += 1
        d += dt.timedelta(days=1)
    ws.row_dimensions[r].height = 75
wb.save(sys.argv[2]); print('ok', sys.argv[2])
