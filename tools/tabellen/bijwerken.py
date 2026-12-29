"""Na het invullen draaien: rekent Status en Ontbreekt opnieuw uit, controleert de tabellen,
en maakt provincies.csv en het overzicht in tabellen/README.md opnieuw.

  python3 tools/tabellen/bijwerken.py [--excel pad.xlsx]     (--excel heeft openpyxl nodig)
"""
import collections, sys
from gemeen import CATEGORIEEN, HUTTEN, KOL, LAND, SOORT, TAB, TYPES, categorie_fout, lees, schrijf, slug, status, via

# alle aantallen gaan over de bewaarde hutten; onbemande en hutten zonder slaapplaats staan er los naast
PKOL = ['Land', 'Provincie', 'Soort', 'Hutten', 'Compleet', 'Deels', 'Leeg', 'Met openingsmaanden',
        'Met overnachtingsprijs', 'Met reserveren', 'Met foto', 'Gevuld (%)', 'Onbemand (telt niet mee)', 'Geen slaapplaats (telt niet mee)',
        'Met gebied', 'Met gebied compleet', 'Met gebied gevuld (%)', 'Zonder gebied', 'Zonder gebied compleet', 'Zonder gebied gevuld (%)', 'Bestand']
BEGIN, EIND = '<!-- overzicht:begin -->', '<!-- overzicht:eind -->'


def gevuld(rs):
    """Aandeel van de vier velden (open, prijs, reserveren, foto) dat is ingevuld."""
    n = sum(4 - (len(r['Ontbreekt'].split(', ')) if r['Ontbreekt'] else 0) for r in rs)
    return round(100 * n / (4 * len(rs))) if rs else ''


def splits(rs):
    """Hutten, compleet en gevuld (%), eerst van de hutten met een gebergte bij Gebied en dan van de rest (vooral almen)."""
    uit = []
    for deel in ([r for r in rs if r['Gebied']], [r for r in rs if not r['Gebied']]):
        uit += [len(deel), sum(r['Status'] == 'compleet' for r in deel), gevuld(deel)]
    return uit


alle, fout, gezien = [], [], {}
for pad in sorted(HUTTEN.glob('*.csv')):
    rs = lees(pad)
    for r in rs:
        r.setdefault('Reserveren via', '')
        r.setdefault('Categorie', '')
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
        if r['Type'] == 'onbewaard':    # zo heette het eerst; kan nog uit een oudere branch komen
            r['Type'] = 'onbemand'
        if r['Type'] not in TYPES:
            fout.append(f"{pad.name} rij {n}: type '{r['Type']}' moet een van deze zijn: {', '.join(TYPES)}")
        if categorie_fout(r):
            fout.append(f"{pad.name} rij {n}: {r['Hut']}: {categorie_fout(r)}")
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
    bew = [r for r in rs if r['Type'] == 'bewaard']
    st = collections.Counter(r['Status'] for r in bew)
    mist = collections.Counter(m for r in bew for m in r['Ontbreekt'].split(', ') if m)
    prov.append(dict(zip(PKOL, [
        rs[0]['Land'], rs[0]['Provincie'], SOORT[pad.name[:2]], len(bew),
        st['compleet'], st['deels'], st['leeg'], *(len(bew) - mist[k] for k in ('open', 'prijs', 'reserveren', 'foto')),
        gevuld(bew), *(sum(r['Type'] == t for r in rs) for t in TYPES[1:]), *splits(bew), f'hutten/{pad.name}'])))
volg = list(LAND.values())
prov.sort(key=lambda p: (volg.index(p['Land']), p['Provincie']))
schrijf(TAB / 'provincies.csv', PKOL, prov)

md = ['| Land | Provincie | Hutten | Compleet | Deels | Leeg | Gevuld | Met gebied (compleet) | Zonder gebied (compleet) | Onbemand (telt niet mee) | Geen slaapplaats (telt niet mee) |', '|---|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|']
md += [f"| {p['Land']} | [{p['Provincie']}]({p['Bestand']}) | {p['Hutten']} | {p['Compleet']} | {p['Deels']} | {p['Leeg']} | "
       f"{str(p['Gevuld (%)']) + '%' if p['Hutten'] else '–'} | {p['Met gebied']} ({p['Met gebied compleet']}) | {p['Zonder gebied']} ({p['Zonder gebied compleet']}) | {p['Onbemand (telt niet mee)']} | {p['Geen slaapplaats (telt niet mee)']} |" for p in prov]
tot = {k: sum(p[k] for p in prov) for k in ('Hutten', 'Compleet', 'Deels', 'Leeg', 'Onbemand (telt niet mee)', 'Geen slaapplaats (telt niet mee)',
                                               'Met gebied', 'Met gebied compleet', 'Zonder gebied', 'Zonder gebied compleet')}
md.append('| **Totaal** | | ' + ' | '.join(f'**{tot[k]}**' for k in ('Hutten', 'Compleet', 'Deels', 'Leeg'))
          + f" | **{gevuld([r for pad, rs in alle if not pad.name.startswith('buiten-') for r in rs if r['Type'] == 'bewaard'])}%** | **{tot['Met gebied']} ({tot['Met gebied compleet']})** | **{tot['Zonder gebied']} ({tot['Zonder gebied compleet']})** | **{tot['Onbemand (telt niet mee)']}** | **{tot['Geen slaapplaats (telt niet mee)']}** |")
lees_mij = TAB / 'README.md'
t = lees_mij.read_text(encoding='utf-8')
voor, rest = t.split(BEGIN)
# een regel per provincie met het aantal hutten per categorie; tussen haakjes hoeveel daarvan compleet zijn
def cel(rs, c):
    deel = [r for r in rs if r['Categorie'] == c]
    if not deel or c in ('alm zonder slaapplaats', 'onbemand'):
        return str(len(deel))
    return f"{len(deel)} ({sum(r['Status'] == 'compleet' for r in deel)})"


KOP = CATEGORIEEN + ('',)
if not any(r['Categorie'] == '' for _, rs in alle for r in rs):
    KOP = CATEGORIEEN
cat = ['| Provincie | ' + ' | '.join(c.capitalize() or 'Nog niet ingedeeld' for c in KOP) + ' |', '|---|' + '--:|' * len(KOP)]
binnen = {pad.name: rs for pad, rs in alle if not pad.name.startswith('buiten-')}
cat += [f"| [{p['Provincie']}]({p['Bestand']}) | " + ' | '.join(cel(binnen[p['Bestand'].split('/')[1]], c) for c in KOP) + ' |' for p in prov]
cat.append('| **Totaal** | ' + ' | '.join(f"**{cel([r for rs in binnen.values() for r in rs], c)}**" for c in KOP) + ' |')
CB, CE = '<!-- categorie:begin -->', '<!-- categorie:eind -->'
v2, r2 = rest.split(CB)
rest = v2 + CB + '\n' + '\n'.join(cat).rstrip() + '\n' + CE + r2.split(CE)[1]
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
