"""Haal openingsteksten op bij gidsen en verenigingen (ronde 2, januari 2027).

Gebruik: python3 gidsen.py cai|c2c|escursionismo invoer.txt uit.json
  cai            invoer: lijst van shelter-nummers (9 cijfers) van https://rifugi.cai.it
  c2c            invoer: lijst van waypoint-nummers van https://www.camptocamp.org
  escursionismo  invoer: lijst van hutpagina's van https://www.escursionismo.it/rifugi-bivacchi/

Het script haalt alleen de tekst op. De maanden lezen we met de hand na, en een hut koppelen
we op plaats en naam. Het mag steeds opnieuw gestart worden: wat er al is, slaat het over.
escursionismo.it vraagt in robots.txt om 5 seconden tussen de pagina's; houd je daaraan.
Van het CAI bewaren we geen namen of telefoonnummers van beheerders.
Niet gebruiken: refuges.info en hribi.net (weren Claude), alpsonline.org en hut-reservation.org.
"""
import html, json, os, re, sys, time, urllib.parse, urllib.request

WACHT = {'cai': 1, 'c2c': 1, 'escursionismo': 5}
CAI = ('geo', 'altitude_geo', 'openingTime_contact', 'status', 'type', 'alias')


def haal(u):
    q = urllib.request.Request(urllib.parse.quote(u, safe=":/%'()"), headers={'User-Agent': 'hut-map-builder/0.1 (personal project)'})
    return urllib.request.urlopen(q, timeout=20).read().decode('utf8', 'replace')


def cai(i):
    m = json.loads(html.unescape(re.search(r'data-page="([^"]+)"', haal('https://rifugi.cai.it/shelters/' + i))[1]))['props']['model']
    # de datums staan in 'data' van het veld, niet in 'value'
    return {'naam': m['title'], 'plek': m.get('geo'), 'bijgewerkt': m.get('updated_at'),
            **{x['name']: x['data'] if x['name'] == 'openingTime_contact' else x['value'] for x in m['fields'] if x['name'] in CAI}}


def c2c(i):
    return json.loads(haal('https://api.camptocamp.org/waypoints/' + i))


def escursionismo(u):
    t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', haal(u))))
    m = re.search(r'Periodo di apertura\s*\|?\s*(.*?)\s*Valle\b', t)
    c = re.search(r'Lat:\s*([\d.]+)\s*Long:\s*([\d.]+)', t)
    h = re.search(r'Quota altitudine\s*\|?\s*(\d+)', t)
    return {'open': m and m[1][:400], 'plek': c and [float(c[1]), float(c[2])], 'hoogte': h and int(h[1])}


if __name__ == '__main__':
    soort, invoer, uit = sys.argv[1:4]
    D = json.load(open(uit)) if os.path.exists(uit) else {}
    for i in open(invoer).read().split():
        if i in D:
            continue
        try:
            D[i] = {'cai': cai, 'c2c': c2c, 'escursionismo': escursionismo}[soort](i)
            json.dump(D, open(uit, 'w'), ensure_ascii=False)
        except Exception as e:
            print(i, str(e)[:80], flush=True)
        time.sleep(WACHT[soort])
    print('klaar', len(D))
