"""Eenmalig (30 december 2026): zet de tabellen om naar de nieuwe opzet, met ID vooraan, telefoon, mail, slapen, eten en halfpension.
  python3 tools/tabellen/ombouw.py [map met bewaarde pagina's]     Draai daarna dichtbij.py en bijwerken.py
Boekingslinks en opmerkingen staan niet meer in de tabellen, maar blijven bewaard in kaart-extra.csv: de kaart gebruikt ze."""
import collections, glob, json, pathlib, re, sys
from urllib.parse import urlparse
from gemeen import EXTRA, HUTTEN, KOL, ROOT, TAB, lees, schrijf
import indelen

H = {h['i']: h for h in json.load(open(ROOT / 'huts.json', encoding='utf-8'))}
P = json.load(open(ROOT / 'prices.json', encoding='utf-8'))
WEB = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
ZELF = re.compile(r'zelf ?ko(ken|ok)|kookt er zelf|zelf kookt|zelfverzorg|eigen keuken|huurhuis|in zijn geheel (te huur|verhuurd)|hele hut wordt verhuurd|per week te huur|verhuurt hutten|vakantieappartement|vakantiehuis', re.I)
BED = re.compile(r'hotelkamers|met kamers|jeugdherberg|huurhuis|vakantieappartement|vakantiehuis|verhuur|te huur|slaapplaatsen(?! volgens)|berghotel|slapen kan (?!alleen)|kookt er zelf|slapen op aanvraag', re.I)
GEEN_HP = re.compile(r'(keine|ohne)\W+(\w+\W+)?(halbpension|HP\b)|halbpension bieten wir nicht|halbpensionsmenü gibt es bei uns nicht', re.I)
BOILER = re.compile(r'verpflegungsangebots? \(z\.\s?b\. halbpension\)', re.I)      # staat in de algemene voorwaarden van veel hutten
# sites van een streek of gemeente: adressen daar zijn niet van de hut
STREEK = re.compile(r'lungau\.at|abtenau|salzkammergut|imst\.at|mostviertel|staegyd|uttendorf|nockalmstrasse|feldamsee|innsbruck\.info|lessach|freizeitpark|komoot|alpenregion|oetk-neunkirchen')
WEBSITE = {'w233647338': 'https://www.alpenverein.at/hochweisssteinhaus/', 'w84131550': 'https://koerner-huette.at/'}      # stonden alleen bij Reserveren
MAIL = re.compile(r'[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[a-zA-Z]{2,}')
hosts = collections.Counter()
host = lambda u: urlparse(u if '//' in u else 'http://' + u).netloc.lower().removeprefix('www.')


def paginas(r):
    """Tekst van de eigen website van de hut; niet van een site die meer hutten deelt, want dan kan het over een andere gaan."""
    h = host(r['Website'].split()[0]) if r['Website'] else ''
    if not WEB or not h or hosts[h] > 1 or re.search(r'alpenverein|naturfreunde|bergwelten|\bdav|oeav|sektion|tirol\.|facebook|google|tourism|skiresort|bergbahn', h) or STREEK.search(h):
        return []
    uit = []
    for d in ('web', 'ren'):
        for f in (WEB / d).glob(r['Id'] + '*.json'):
            uit += [t for u, t in json.load(open(f)).get('pag', {}).items() if host(u) == h]
    return uit


def nummers(t):
    uit = []
    for x in re.split(r'\s*[;,]\s*|\s+[-/]\s+(?=\+|0\d)', t):
        x = re.sub(r'\s+', ' ', x.strip())
        if len(re.sub(r'\D', '', x)) >= 6 and re.sub(r'\D', '', x)[-7:] not in [re.sub(r'\D', '', y)[-7:] for y in uit]:
            uit.append(x)
    return uit


def contact(r, tekst, tel):
    delen = r['Reserveren'].split(' · ')
    h = H.get(r['Id'], {})
    mail = [m for p in delen if '@' in p and not p.startswith('http') for m in [p.strip()]] or MAIL.findall(h.get('em') or '')
    fon = [n for p in delen if p and not p.startswith('http') and '@' not in p and p != 'niet nodig' for n in nummers(p)] or nummers(h.get('ph') or '')
    if r['Land'] == 'Oostenrijk' and tekst:
        t = '\n'.join(tekst)
        if not mail:
            eigen = host(r['Website'].split()[0]).split('.')[0]
            k = [m for m in MAIL.findall(t) if m.split('@')[1].split('.')[0] == eigen or re.search(r'@(gmail|gmx|aon|a1|hotmail|outlook|yahoo|icloud|sbg|tirol|utanet|drei|me)\b', m)]
            if k: mail = [collections.Counter(k).most_common(1)[0][0]]; tel['mail van website'] += 1
        if not fon:
            k = [re.sub(r'\s+', ' ', x).strip() for x in re.findall(r'(?:\+|00)43[\d ()/.-]{7,18}\d', t)]
            if k: fon = [collections.Counter(k).most_common(1)[0][0]]; tel['telefoon van website'] += 1
    return '; '.join(fon), '; '.join(dict.fromkeys(mail))


def main():
    oud = {p: lees(p) for p in sorted(HUTTEN.glob('*.csv'))}
    if any('ID' in r for rs in oud.values() for r in rs[:1]):
        sys.exit('de tabellen zijn al omgebouwd')
    hosts.update(host(r['Website'].split()[0]) for rs in oud.values() for r in rs if r['Website'])
    extra, tel = [], collections.Counter()
    for pad, rs in oud.items():
        nieuw = []
        for r in rs:
            i, op, cat, typ = r['Id'], r['Opmerking'], r['Categorie'], r['Type']
            pl = {} if 'andere hut' in op else P.get(i, {}).get('c', {})
            t = paginas(r)
            tekst = BOILER.sub('', '\n'.join(t))
            geen_hp = bool(GEEN_HP.search(tekst)) and not r['Richtprijs halfpension'] and 'halfpension' not in r['Richtprijs overnachting']
            hp_tekst = re.search(r'halbpension|half[- ]board|\bHP\b(?=[ |:\n,.])(?<!\d)', tekst, re.I) and '\ufffd' not in tekst
            zelf = bool(ZELF.search(op))
            # slapen
            if typ == 'geen slaapplaats': sl = 'false'
            elif typ == 'onbemand': sl = 'true'
            elif cat == 'slapen onbekend': sl = ''
            elif 'voorgoed gesloten' in op: sl = ''
            elif cat == 'anders': sl = 'true' if indelen.slaapt(r) or BED.search(op) else ''
            elif r['Nagekeken op'] or indelen.slaapt(r) or indelen.VER.search(H.get(i, {}).get('op', '') + ' ' + r['Hut']): sl = 'true'
            else: sl = ''; tel['berghut, slapen niet bevestigd'] += 1
            # eten en halfpension
            hp = not geen_hp and bool(r['Richtprijs halfpension'] or 'halfpension' in r['Richtprijs overnachting'] or pl.get('hp') or hp_tekst or re.search(r'halfpension', op))
            if typ == 'onbemand' or zelf: et = 'false'
            elif typ == 'geen slaapplaats': et = '' if 'bergredding' in op else 'true'
            elif hp or pl.get('ontbijt') or 'ontbijt' in r['Richtprijs overnachting']: et = 'true'
            elif r['Nagekeken op'] and r['Open'] not in ('', 'gesloten'): et = 'true'
            elif re.search(r'speisekarte|hausmannskost|jause|regionale (küche|spezialit)|kulinar', tekst, re.I): et = 'true'
            else: et = ''
            ha = 'false' if typ == 'onbemand' or zelf or geen_hp or sl == 'false' else 'true' if hp else ''
            fon, mail = contact(r, t, tel)
            soort = {'berghut': 'berghut', 'alm met slaapplaats': 'alm', 'alm zonder slaapplaats': 'alm', 'onbemand': 'onbemand', 'anders': 'anders'}.get(cat, '')
            if not soort:      # slapen onbekend: alleen de naam zegt iets over het soort
                n = r['Hut']
                soort = 'anders' if indelen.AND.search(n) else 'alm' if indelen.ALM.search(n) and not re.search(r'\brif(ugio|\.)|\brefuge|\bcapanna|\bcabane|\bchamanna', n, re.I) else \
                    'berghut' if re.search(r'\brif(ugio|\.)|\brefuge|\bcapanna|\bcabane|\bc(h)?amon?na|\bchamanna|schutzh', n, re.I) else ''
            nieuw.append({'ID': i, 'Naam': r['Hut'], 'Hoogtemeters': r['Hoogte (m)'], 'Land': r['Land'], 'Provincie': r['Provincie'], 'Gebied': r['Gebied'],
                          'Type': soort, 'Slapen': sl, 'Eten': et, 'Halfpension': ha, 'Open': r['Open'],
                          'Richtprijs overnachting': '-' if sl == 'false' else r['Richtprijs overnachting'],
                          'Richtprijs halfpension': '-' if ha == 'false' else r['Richtprijs halfpension'],
                          'Reserveren via': r['Reserveren via'], 'Telefoon': fon, 'Mail': mail, 'Foto': r['Foto'], 'Website': r['Website'] or WEBSITE.get(i, ''),
                          'Opgehaald op': r['Opgehaald op'], 'Nagekeken op': r['Nagekeken op'], 'Bron': r['Bron']})
            link = ' · '.join(p for p in r['Reserveren'].split(' · ') if p.startswith('http'))
            if link or op:
                extra.append({'ID': i, 'Naam': r['Hut'], 'Boekingslink': link, 'Opmerking': op})
            for k in ('Slapen', 'Eten', 'Halfpension', 'Type'): tel[k, nieuw[-1][k]] += 1
        schrijf(pad, KOL, nieuw)
    schrijf(EXTRA, ['ID', 'Naam', 'Boekingslink', 'Opmerking'], extra)
    for f in [*(TAB / 'fotos').glob('*.csv'), TAB / 'fouten-op-de-site.csv']:
        rs = lees(f)
        rs = [{{'Id': 'ID', 'Hut': 'Naam'}.get(k, k): v for k, v in r.items()} for r in rs]
        schrijf(f, list(rs[0]), rs)
    for k, v in sorted(tel.items(), key=str): print(v, k)


if __name__ == '__main__':
    main()
