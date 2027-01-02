"""Plaatsnamen voor het zoekveld (steden, dorpen, gehuchten, stadsdelen) uit OpenStreetMap -> places.json.
  python3 -I places.py haal            Oostenrijk, Zwitserland, Liechtenstein, Beieren en Slovenië via Overpass -> /tmp/w/pl/*.json
  python3 -I places.py maak <uit.json> samenvoegen met de extracten van Italië en Frankrijk (/tmp/w/osm/<regio>.osm.pbf, zie OSM hieronder)
Nodig: osmium, shapely. Het script leest de Alpen-polygoon uit alps_poly.py in dezelfde map.
places.json = {r: [gebied], p: [[naam, lat, lon, soort, gebied-nr, andere namen gescheiden door | (kan ontbreken)]]}
soort: 0 stad, 1 dorp, 2 stadsdeel, 3 gehucht. Binnen een soort staan de grootste plaatsen eerst."""
import sys,os,json,glob,time,math,collections,urllib.request,urllib.parse
W='/tmp/w/pl/';X='/tmp/w/osm/'
OSM='piemonte valle_aosta lombardia trentino_alto_adige veneto friuli_venezia_giulia rhone_alpes provence_alpes_cote_d_azur'.split() # https://download.openstreetmap.fr/extracts/europe/{italy,france}/
SOORT={'city':0,'town':0,'village':1,'suburb':2,'hamlet':3}
BUF={0:.35,1:.1,2:.02,3:.02} # graden buiten de Alpen-polygoon; grote steden aan de rand (München, Milaan, Zürich) horen erbij
NL={'Kärnten':'Karinthië','Oberösterreich':'Opper-Oostenrijk','Niederösterreich':'Neder-Oostenrijk','Steiermark':'Stiermarken','Wien':'Wenen','Bayern':'Beieren','Slovenija':'Slovenië',
 'Bern/Berne':'Bern','Graubünden/Grischun/Grigioni':'Graubünden','Valais/Wallis':'Wallis','Fribourg/Freiburg':'Fribourg','Bolzano - Bozen':'Zuid-Tirol','Provincia di Trento':'Trentino',
 "Valle d'Aosta / Vallée d'Aoste":"Valle d'Aosta",'Torino':'Turijn','Milano':'Milaan','Venezia':'Venetië','Genova':'Genua','Genève':'Genève'}
def haal():
    os.makedirs(W,exist_ok=True)
    for c,a,b in(('AT','area["ISO3166-2"~"^AT-"][admin_level=4]','46.3,9.4,48.3,16.6'),('CH','area["ISO3166-2"~"^CH-"][admin_level=4]','45.7,5.9,47.9,10.6'),('LI','area["ISO3166-1"="LI"]','47,9.4,47.3,9.7'),
                 ('DE','area["ISO3166-2"="DE-BY"]','47.2,9.5,48.3,13.4'),('SI','area["ISO3166-1"="SI"][admin_level=2]','45.4,13.3,46.9,16.6')):
        q=f'[out:json][timeout:200][bbox:{b}];{a}->.r;foreach.r->.a(.a out tags;node(area.a)[place~"^(city|town|village|hamlet|suburb)$"][name];out;);'
        for t in range(8):
            try:
                r=urllib.request.Request('https://overpass.private.coffee/api/interpreter',urllib.parse.urlencode({'data':q}).encode(),{'User-Agent':'hut-map-builder/0.1 (personal project)'})
                s=urllib.request.urlopen(r,timeout=240).read();j=json.loads(s)
                if j.get('remark'):raise ValueError(j['remark'])
                open(W+c+'.json','wb').write(s);print(c,len(j['elements']),flush=True);break
            except Exception as e:print(c,'opnieuw',str(e)[:90],flush=True);time.sleep(5+5*t)
        else:sys.exit('mislukt: '+c)
def extract(n):
    """plaatsen en provincies/departementen uit één extract; de plaats krijgt het gebied waar hij in ligt"""
    import osmium;from osmium.filter import KeyFilter;from shapely import from_wkb,Point;from shapely.prepared import prep
    f=X+n+'.osm.pbf';wkb=osmium.geom.WKBFactory();P=[];G=[]
    for o in osmium.FileProcessor(f,osmium.osm.NODE).with_filter(KeyFilter('place')):
        if 'name' in o.tags and o.tags['place'] in SOORT:P.append((dict(o.tags),o.location.lat,o.location.lon))
    iso=('IT-','FR-')
    for o in osmium.FileProcessor(f).with_areas(osmium.filter.KeyFilter('ISO3166-2')).with_filter(KeyFilter('ISO3166-2')):
        if o.is_area() and o.tags['ISO3166-2'].startswith(iso) and (o.tags.get('admin_level')=='6' or o.tags['ISO3166-2']=='IT-23'):
            g=from_wkb(wkb.create_multipolygon(o));G.append((o.tags['name'],prep(g)))
    return n,[(t,a,b,next((k for k,g in G if g.contains(Point(b,a))),None)) for t,a,b in P],[k for k,_ in G]
def maak(uit):
    from concurrent.futures import ProcessPoolExecutor;from shapely import Point;from shapely.prepared import prep
    sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));from alps_poly import ALPS
    A={k:prep(ALPS.buffer(b)) for k,b in BUF.items()};R=[]
    for c in('AT','CH','LI','DE','SI'):
        g=None
        for e in json.load(open(f'{W}{c}.json'))['elements']:
            if e['type']=='node':R.append((e['tags'],e['lat'],e['lon'],g))
            else:g=e['tags']['name']
    with ProcessPoolExecutor(3) as x:
        for n,p,g in x.map(extract,OSM):
            q=[r for r in p if r[3]];print(n,len(p),'plaatsen,',len(p)-len(q),'buiten de gebieden',g);R+=q # buiten = buurland of een gebied dat in een ander extract zit
    L=[]
    for t,a,b,g in R:
        s=SOORT[t['place']]
        if not A[s].contains(Point(b,a)):continue
        try:pop=int(''.join(c for c in t.get('population','0') if c.isdigit()) or 0)
        except ValueError:pop=0
        nm=t['name'].strip();alt=[]
        for k in('name:nl','name:de','name:it','name:fr','name:sl','name:rm','name:lld','name:en','alt_name','short_name'):
            for v in t.get(k,'').split(';'):
                v=v.strip()
                if v and v.lower() not in nm.lower() and v.lower() not in(x.lower() for x in alt):alt.append(v)
        L.append((s,-pop,nm,round(a,4),round(b,4),NL.get(g,g),alt))
    L.sort(key=lambda x:x[:5]);zien=collections.defaultdict(list);Q=[]
    for x in L: # dezelfde naam binnen 1,5 km: één keer, de grootste soort
        v=zien[x[2].lower()]
        if any(math.hypot((x[3]-y[0])*111.2,(x[4]-y[1])*111.2*math.cos(math.radians(x[3])))<1.5 for y in v):continue
        v.append(x[3:5]);Q.append(x)
    r=sorted({x[5] for x in Q});I={k:i for i,k in enumerate(r)}
    json.dump({'r':r,'p':[[n,a,b,s,I[g]]+(['|'.join(alt)] if alt else []) for s,_,n,a,b,g,alt in Q]},open(uit,'w'),ensure_ascii=False,separators=(',',':'))
    print(len(Q),collections.Counter(x[0] for x in Q),collections.Counter(x[5] for x in Q))
if __name__=='__main__':haal() if sys.argv[1]=='haal' else maak(sys.argv[2])
