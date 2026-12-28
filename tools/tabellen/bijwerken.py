"""Na het invullen draaien: rekent Status en Ontbreekt opnieuw uit, controleert de tabellen,
en maakt provincies.csv en het overzicht in tabellen/README.md opnieuw.

  python3 tools/tabellen/bijwerken.py [--excel pad.xlsx]     (--excel heeft openpyxl nodig)
"""
import collections, sys
from gemeen import HUTTEN, KOL, LAND, SOORT, TAB, lees, schrijf, slug, status, via

PKOL = ['Land', 'Provincie', 'Soort', 'Hutten', 'Bewaard', 'Onbewaard', 'Compleet', 'Deels', 'Leeg', 'Met openingsmaanden',
        'Met overnachtingsprijs', 'Met reserveren', 'Met foto', 'Gevuld (%)', 'Bewaard gevuld (%)', 'Bestand']
BEGIN, EIND = '<!-- overzicht:begin -->', '<!-- overzicht:eind -->'


def gevuld(rs):
    """Aandeel van de vier velden (open, prijs, reserveren, foto) dat is ingevuld."""
    n = sum(4 - (len(r['Ontbreekt'].split(', ')) if r['Ontbreekt'] else 0) for r in rs)
    return round(100 * n / (4 * len(rs))) if rs else ''


alle, fout, gezien = [], [], {}
for pad in sorted(HUTTEN.glob('*.csv')):
    rs = lees(pad)
    for r in rs:
        r.setdefault('Reserveren via', '')
    if not rs or set(rs[0]) != set(KOL):
        fout.append(f'{pad.name}: kolommen kloppen niet')
        continue
    for n, r in enumerate(rs, 2):
        if None in r or None in r.values():
            fout.append(f'{pad.name} rij {n}: aantal kolommen klopt niet')
            continue
        if r['Id'] in gezien:
            fout.append(f"{pad.name} rij {n}: id {r['Id']} staat ook in {gezien[r['Id']]}")
        gezien[r['Id']] = pad.name
        if r['Type'] not in ('bewaard', 'onbewaard'):
            fout.append(f"{pad.name} rij {n}: type '{r['Type']}' moet bewaard of onbewaard zijn")
        if r['Land'] in LAND.values():
            code = next(c for c, l in LAND.items() if l == r['Land'])
            if pad.name != f"{code}-{slug(r['Provincie'])}.csv":
                fout.append(f"{pad.name} rij {n}: {r['Hut']} hoort bij {r['Provincie']}")
        status(r)
        via(r)
    alle.append((pad, rs))
if fout:
    sys.exit('Niets gewijzigd, los dit eerst op:\n' + '\n'.join(fout))

prov = []
for pad, rs in alle:
    schrijf(pad, KOL, rs)
    if pad.name.startswith('buiten-'):
        continue
    st = collections.Counter(r['Status'] for r in rs)
    bew = [r for r in rs if r['Type'] == 'bewaard']
    mist = collections.Counter(m for r in rs for m in r['Ontbreekt'].split(', ') if m)
    prov.append(dict(zip(PKOL, [
        rs[0]['Land'], rs[0]['Provincie'], SOORT[pad.name[:2]], len(rs), len(bew), len(rs) - len(bew),
        st['compleet'], st['deels'], st['leeg'], *(len(rs) - mist[k] for k in ('open', 'prijs', 'reserveren', 'foto')),
        gevuld(rs), gevuld(bew), f'hutten/{pad.name}'])))
volg = list(LAND.values())
prov.sort(key=lambda p: (volg.index(p['Land']), p['Provincie']))
schrijf(TAB / 'provincies.csv', PKOL, prov)

md = ['| Land | Provincie | Hutten | Bewaard | Compleet | Deels | Leeg | Gevuld | Bewaard gevuld |', '|---|---|--:|--:|--:|--:|--:|--:|--:|']
md += [f"| {p['Land']} | [{p['Provincie']}]({p['Bestand']}) | {p['Hutten']} | {p['Bewaard']} | {p['Compleet']} | {p['Deels']} | {p['Leeg']} | "
       f"{p['Gevuld (%)']}% | {str(p['Bewaard gevuld (%)']) + '%' if p['Bewaard'] else '–'} |" for p in prov]
lees_mij = TAB / 'README.md'
t = lees_mij.read_text(encoding='utf-8')
voor, rest = t.split(BEGIN)
lees_mij.write_text(voor + BEGIN + '\n' + '\n'.join(md) + '\n' + EIND + rest.split(EIND)[1], encoding='utf-8')

if '--excel' in sys.argv:
    import openpyxl
    from openpyxl.styles import Font
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for naam, kol, rijen in (('Provincies', PKOL, prov), ('Hutten', KOL, [r for _, rs in alle for r in rs])):
        ws = wb.create_sheet(naam)
        ws.append(kol)
        for r in rijen:
            ws.append([int(v) if k == 'Hoogte (m)' and v else None if v == '' else v for k, v in ((k, r[k]) for k in kol)])
        for c in ws[1]:
            c.font = Font(bold=True)
            ws.column_dimensions[c.column_letter].width = 32 if c.value in ('Hut', 'Reserveren', 'Bron', 'Website', 'Opmerking') else 18
        ws.freeze_panes = 'B2' if naam == 'Hutten' else 'C2'
        ws.auto_filter.ref = ws.dimensions
        # tekst die met = begint is geen formule
        for rij in ws.iter_rows(min_row=2):
            for c in rij:
                if c.data_type == 'f':
                    c.data_type = 's'
    wb.save(sys.argv[sys.argv.index('--excel') + 1])
print(len(prov), 'provincies,', sum(len(rs) for _, rs in alle), 'hutten', collections.Counter(r['Status'] for _, rs in alle for r in rs))
