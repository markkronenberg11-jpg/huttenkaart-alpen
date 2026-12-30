"""Na het invullen draaien: rekent Status opnieuw uit, controleert de tabellen,
en maakt provincies.csv en het overzicht in tabellen/README.md opnieuw.

  python3 tools/tabellen/bijwerken.py [--excel pad.xlsx]     (--excel heeft openpyxl nodig)
"""
import collections, sys
from gemeen import HUTTEN, KOL, LAND, NODIG, SOORT, TAB, lees, mist, recht, rij_fout, schrijf, slug, status, via

# alle aantallen gaan over de hutten die meetellen; onbemande hutten staan er los naast
PKOL = ['Land', 'Provincie', 'Soort', 'Hutten', 'Compleet', 'Deels', 'Leeg', 'Gevuld (%)', 'Met openingsmaanden', 'Met prijs of streepje', 'Met contact', 'Met foto',
        'Berghutten', 'Berghutten compleet', 'Almen', 'Almen compleet', 'Anders', 'Anders compleet', 'Type onbekend', 'Slapen onbekend', 'Geen slaapplaats', 'Onbemand (telt niet mee)', 'Bestand']
BEGIN, EIND = '<!-- overzicht:begin -->', '<!-- overzicht:eind -->'


def gevuld(rs):
    """Aandeel van de vier dingen (open, prijs of streepje, contact, foto) dat bekend is."""
    return round(100 * sum(4 - len(mist(r)) for r in rs) / (4 * len(rs))) if rs else ''


def telling(alle):
    rs = [r for r in alle if r['Type'] != 'onbemand']
    st, m = collections.Counter(r['Status'] for r in rs), collections.Counter(x for r in rs for x in mist(r))
    uit = [len(rs), st['compleet'], st['deels'], st['leeg'], gevuld(rs), *(len(rs) - m[k] for k in NODIG)]
    for t in ('berghut', 'alm', 'anders'):
        deel = [r for r in rs if r['Type'] == t]
        uit += [len(deel), sum(r['Status'] == 'compleet' for r in deel)]
    return dict(zip(PKOL[3:], uit + [sum(not r['Type'] for r in rs), sum(not r['Slapen'] for r in rs), sum(r['Slapen'] == 'false' for r in rs), len(alle) - len(rs)]))


alle, fout, gezien = [], [], {}
for pad in sorted(HUTTEN.glob('*.csv')):
    rs = lees(pad)
    if not rs or set(rs[0]) != set(KOL):
        fout.append(f'{pad.name}: kolommen kloppen niet')
        continue
    for n, r in enumerate(rs, 2):
        if None in r or None in r.values():
            fout.append(f'{pad.name} rij {n}: aantal kolommen klopt niet')
            continue
        if r['ID'] in gezien:
            fout.append(f"{pad.name} rij {n}: id {r['ID']} staat ook in {gezien[r['ID']]}")
        gezien[r['ID']] = pad.name
        recht(r)
        if rij_fout(r):
            fout.append(f"{pad.name} rij {n}: {r['Naam']}: {rij_fout(r)}")
        if r['Land'] in LAND.values():
            code = next(c for c, l in LAND.items() if l == r['Land'])
            if pad.name != f"{code}-{slug(r['Provincie'])}.csv":
                fout.append(f"{pad.name} rij {n}: {r['Naam']} hoort bij {r['Provincie']}")
        status(r)
        via(r)
    alle.append((pad, rs))
if fout:
    sys.exit('Niets gewijzigd, los dit eerst op:\n' + '\n'.join(fout))

for pad, rs in alle:
    schrijf(pad, KOL, rs)
binnen = [(pad, rs) for pad, rs in alle if not pad.name.startswith('buiten-')]
prov = [{'Land': rs[0]['Land'], 'Provincie': rs[0]['Provincie'], 'Soort': SOORT[pad.name[:2]], **telling(rs), 'Bestand': f'hutten/{pad.name}'} for pad, rs in binnen]
volg = list(LAND.values())
prov.sort(key=lambda p: (volg.index(p['Land']), p['Provincie']))
schrijf(TAB / 'provincies.csv', PKOL, prov)


def regel(p, naam, v=''):
    c = [p['Hutten'], p['Compleet'], p['Deels'], p['Leeg'], f"{p['Gevuld (%)']}%" if p['Hutten'] else '-',
         *(f'{p[k]} ({p[k + " compleet"]})' for k in ('Berghutten', 'Almen', 'Anders')), p['Type onbekend'], p['Slapen onbekend'], p['Onbemand (telt niet mee)']]
    return f"| {naam} | " + ' | '.join(f'{v}{x}{v}' for x in c) + ' |'


md = ['| Land | Provincie | Hutten | Compleet | Deels | Leeg | Gevuld | Berghut (compleet) | Alm (compleet) | Anders (compleet) | Type onbekend | Slapen onbekend | Onbemand (telt niet mee) |', '|---|---|' + '--:|' * 11]
for l in volg:
    md += [regel(p, f"{l} | [{p['Provincie']}]({p['Bestand']})") for p in prov if p['Land'] == l]
    md.append(regel(telling([r for _, rs in binnen for r in rs if r['Land'] == l]), f'**{l}** | **samen**', '**'))
md.append(regel(telling([r for _, rs in binnen for r in rs]), '**Totaal** | ', '**'))
lees_mij = TAB / 'README.md'
t = lees_mij.read_text(encoding='utf-8')
lees_mij.write_text(t.split(BEGIN)[0] + BEGIN + '\n' + '\n'.join(md) + '\n' + EIND + t.split(EIND)[1], encoding='utf-8')

if '--excel' in sys.argv:
    import openpyxl
    from openpyxl.styles import Font
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for naam, kol, rijen in (('Provincies', PKOL, prov), ('Hutten', KOL, [r for _, rs in alle for r in rs])):
        ws = wb.create_sheet(naam)
        ws.append(kol)
        for r in rijen:
            ws.append([int(v) if k == 'Hoogtemeters' and v else None if v == '' else v for k, v in ((k, r[k]) for k in kol)])
        for c in ws[1]:
            c.font = Font(bold=True)
            ws.column_dimensions[c.column_letter].width = 32 if c.value in ('Naam', 'Mail', 'Bron', 'Website', 'Toppen dichtbij', 'Klettersteigen dichtbij', 'Andere activiteiten') else 18
        ws.freeze_panes = 'C2' if naam == 'Hutten' else 'C2'
        ws.auto_filter.ref = ws.dimensions
        # tekst die met = begint is geen formule
        for rij in ws.iter_rows(min_row=2):
            for c in rij:
                if c.data_type == 'f':
                    c.data_type = 's'
    wb.save(sys.argv[sys.argv.index('--excel') + 1])
print(len(prov), 'provincies,', sum(len(rs) for _, rs in alle), 'hutten', collections.Counter(r['Status'] for _, rs in alle for r in rs))
