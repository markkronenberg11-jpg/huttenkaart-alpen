"""Controleert de websites in de tabellen: werkt de link, gaat hij naar een goksite of een domein dat te koop staat,
en staat de naam van de hut op de pagina. Leest elke site één keer; sites die in robots.txt Claude of alle bots weren,
worden overgeslagen. Uitkomst in de werkmap (niet in de repository): /tmp/w/web/check.csv

  python3 tools/tabellen/websites_check.py [werkmap]"""
import concurrent.futures as cf, csv, html, os, re, sys, unicodedata, urllib.error, urllib.parse, urllib.request, urllib.robotparser
from gemeen import HUTTEN, lees

W = sys.argv[1] if len(sys.argv) > 1 else '/tmp/w/web'
os.makedirs(W, exist_ok=True)
UA = 'hut-map-builder/0.1 (personal project)'
GOKKEN = re.compile(r'\b(casino|casinos|slot gacor|gacor|togel|judi|sportwetten|wettanbieter|online.?wetten|spielautomaten|slots?\s+online|'
                    r'freispiele|no deposit|sbobet|pragmatic play|bonus ohne einzahlung|maxwin|situs)\b', re.I)
TE_KOOP = re.compile(r'domain (is |steht )?(for sale|zu verkaufen|kaufen)|diese domain|this domain (is|may be) for sale|sedo|dan\.com|afternic|'
                     r'domain parking|parked (free|domain)|buy this domain|hugedomains|domain.?name.?for.?sale', re.I)
LEEG = re.compile(r'account ist (zur zeit )?nicht erreichbar|account (has been )?suspended|this account has been suspended|'
                  r'welcome to nginx|apache2 (ubuntu|debian) default page|^\s*it works!|index of /|domain (is )?not configured|'
                  r'website (is )?(coming soon|under construction)|diese (web)?seite (ist )?(im aufbau|in kürze)|baustelle|'
                  r'domain (wurde )?(erfolgreich )?registriert|webhosting.*(eingerichtet|aktiviert)', re.I)
ALGEMEEN = r'\b(hütte|huette|hutte|haus|schutzhaus|schutzhütte|alm|alpe|alp|rifugio|refuge|cabane|capanna|chamanna|bivacco|berggasthof|' \
           r'gasthof|gasthaus|neue|alte|und|am|an|auf|der|die|das|di|del|della|de|la|le|du|des)\b'


def plat(s):
    s = s.lower().replace('ß', 'ss')
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()


def kern(naam):
    """De woorden van de naam die iets zeggen (geen 'Hütte', 'Rifugio', ...), zonder umlauten."""
    s = re.sub(r'\(.*?\)', ' ', naam.lower()).replace('-', ' ').replace('/', ' ')
    return [plat(w) for w in re.sub(ALGEMEEN, ' ', s).split() if len(plat(w)) >= 4]


robots = {}


def ascii_url(url):
    """'adolf-pichler-hütte.at' wordt 'xn--adolf-pichler-htte-06b.at', en spaties en umlauten in het pad worden gecodeerd."""
    p = urllib.parse.urlsplit(url.strip())
    host = p.hostname.encode('idna').decode() if p.hostname else ''
    netloc = host + (f':{p.port}' if p.port else '')
    return urllib.parse.urlunsplit((p.scheme, netloc, urllib.parse.quote(p.path, safe='/%:@'), urllib.parse.quote(p.query, safe='=&%'), ''))


def mag(url):
    p = urllib.parse.urlsplit(url)
    basis = f'{p.scheme}://{p.netloc}'
    if basis not in robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            r = urllib.request.urlopen(urllib.request.Request(basis + '/robots.txt', headers={'User-Agent': UA}), timeout=15)
            rp.parse(r.read().decode('utf-8', 'replace').splitlines())
        except Exception:
            rp.parse([])
        robots[basis] = rp
    rp = robots[basis]
    return all(rp.can_fetch(a, url) for a in ('ClaudeBot', 'Claude-Web', 'anthropic-ai', UA))


def check(url, namen, poging=0):
    uit = _check(url, namen)
    if 'Name or service not known' in uit['Melding'] or 'Temporary failure in name resolution' in uit['Melding']:
        if poging < 3:
            import time
            time.sleep(3 * (poging + 1))
            return check(url, namen, poging + 1)
    return uit


def _check(url, namen):
    uit = {'Website': url, 'Hutten': '; '.join(sorted(set(namen))), 'Code': '', 'Eindadres': '', 'Titel': '', 'Melding': ''}
    try:
        orig, url = url, ascii_url(url)
        if not mag(url):
            uit['Melding'] = 'overgeslagen: robots.txt weert Claude of alle bots'
            return uit
        r = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'de,en;q=0.8'}), timeout=25)
        body = r.read(800_000).decode('utf-8', 'replace')
        uit['Code'], uit['Eindadres'] = r.status, r.url
    except urllib.error.HTTPError as e:
        uit['Code'], uit['Melding'] = e.code, f'foutcode {e.code}'
        return uit
    except Exception as e:
        uit['Melding'] = 'onbereikbaar: ' + (str(getattr(e, 'reason', e)) or type(e).__name__)[:80]
        return uit
    t = re.search(r'<title[^>]*>(.*?)</title>', body, re.I | re.S)
    uit['Titel'] = html.unescape(t.group(1)).strip()[:120] if t else ''
    tekst = html.unescape(re.sub(r'(?s)<(script|style)\b.*?</\1>|<[^>]+>', ' ', body))
    m = []
    g = GOKKEN.findall(tekst + ' ' + uit['Titel'])
    if g:
        m.append('gokken? (' + ', '.join(sorted({x.lower() for x in g})[:4]) + ')')
    if LEEG.search(uit['Titel']) or (len(tekst.split()) < 300 and LEEG.search(tekst)):
        m.append('dode of lege site?')
    if TE_KOOP.search(tekst + ' ' + uit['Titel']):
        m.append('te koop of geparkeerd?')
    host = lambda u: urllib.parse.urlsplit(u).netloc.lower().removeprefix('www.')
    if host(uit['Eindadres']) != host(url) and host(uit['Eindadres']) != host(orig):
        m.append(f'doorgestuurd naar {host(uit["Eindadres"])}')
    pagina = plat(tekst + ' ' + uit['Titel'] + ' ' + uit['Eindadres'])
    woorden = {w for n in namen for w in kern(n)}
    if woorden and not any(w in pagina for w in woorden):
        m.append('naam van de hut niet op de pagina')
    uit['Melding'] = '; '.join(m)
    return uit


if __name__ == '__main__':
    sites = {}
    for pad in sorted(HUTTEN.glob('*.csv')):
        for r in lees(pad):
            if r['Website']:
                sites.setdefault(r['Website'], []).append(f"{r['Naam']} ({pad.stem})")
    print(len(sites), 'websites', flush=True)
    # hervatten: wat al gecontroleerd is (en niet op DNS mislukte) wordt niet opnieuw gelezen
    eerder = {}
    if os.path.exists(f'{W}/check.csv'):
        eerder = {r['Website']: r for r in csv.DictReader(open(f'{W}/check.csv', encoding='utf-8'))
                  if 'Name or service not known' not in r['Melding'] and 'name resolution' not in r['Melding']}
    rijen = [eerder[u] for u in sites if u in eerder]
    todo = [(u, n) for u, n in sites.items() if u not in eerder]
    print(len(todo), 'nog te doen', flush=True)
    with cf.ThreadPoolExecutor(3) as ex:
        for i, x in enumerate(ex.map(lambda kv: check(*kv), todo), 1):
            rijen.append(x)
            if i % 100 == 0:
                print(i, flush=True)
    with open(f'{W}/check.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(rijen[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(sorted(rijen, key=lambda r: (not r['Melding'], r['Melding'], r['Hutten'])))
    import collections
    print(collections.Counter(re.sub(r'[ (:].*', '', r['Melding']) or 'goed' for r in rijen))
    print('KLAAR', f'{W}/check.csv', flush=True)
