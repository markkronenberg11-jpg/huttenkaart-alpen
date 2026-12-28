# Vul aan met Commons-foto's die een locatie hebben EN de naam van de hut of top in de titel.
# Invoer: geo_alpen.txt (page_id, locatie) en titels.tsv (page_id, titel) uit de Commons-dumps, k1.json.
# Uitvoer: /tmp/w/foto/k2.json {id: [titels, beste eerst]}
import json,re,math,unicodedata
R='/home/user/huttenkaart-alpen/'
T={}
for l in open('/tmp/w/foto/titels.tsv',encoding='utf8',errors='replace'):
    a,_,t=l.rstrip('\n').partition('\t')
    if re.search(r'\.jpe?g$',t,re.I): T[int(a)]=t.replace('_',' ')
def plat(s):
    s=unicodedata.normalize('NFKD',s.replace('ß','ss')).encode('ascii','ignore').decode().lower()
    return re.sub(r'\s+',' ',re.sub(r'[^a-z0-9]+',' ',s)).strip()
UIT=re.compile(r'\b(blick v|aussicht|view from|seen from|gesehen v|vom gipfel|vista d|panorama d|vue d|depuis|dalla|dal|from|von der|vom|ab|karte|map|schild|wegweiser|sign|sentiero|weg|steig|bahn|lift|parkplatz|see|lake|lago|lac|flower|blume|pflanze|kapelle|kirche|chapel|church|stempel|speisekarte|menu|toilet|wc|flora|fauna|insect|butterfly|unfall|gedenk|memorial|plaque|tafel|winterraum|interior|innen|trail|path|route|bus|train|gondel|dog|hund|cow|kuh|kuhe|sheep|schaf)\b')
FOUT2=re.compile(r'wegweiser|kirche|kapelle|segnavia|aussichtsturm|playground|spielplatz|archeovia|parkplatz|bergstation|talstation|seilbahn|skilift|bahnhof|\bda\b|\bdietro\b|\barea\b')
g={};
for l in open('/tmp/w/foto/geo_alpen.txt'):
    p=l.rstrip('\n').split(',');i=int(p[0])
    if i in T: la,lo=float(p[3]),float(p[4]); g.setdefault((int(la*50),int(lo*50)),[]).append((la,lo,plat(T[i]),T[i]))
k1=json.load(open('/tmp/w/foto/k1.json'))
GEN={'hutte','haus','rifugio','refuge','cabane','bivacco','bivouac','alm','alpe','berghaus','capanna','chalet','gite','biwak','malga','baita','casera','berggasthaus','gasthaus','schutzhutte','abri','ref','rif','di','de','du','la','le','il','del','della','des','al','a','monte','mont'}
def varianten(n,top):
    v=set()
    for d in re.split(r'\s*(?:/| - | – |\(|\)|,|;)\s*',n):
        p=plat(d);w=[x for x in p.split() if x not in GEN]
        if len(''.join(w))>=(5 if top else 4) and not p.isdigit(): v.add(p)
    return v
out={}
for fn,top in(('huts.json',0),('peaks.json',1)):
    for h in json.load(open(R+fn)):
        if h.get('img')==1: continue  # had al een foto (Tirol)
        if h['i'] in k1: continue
        vs=varianten(h['n'],top)
        if not vs: continue
        rx=re.compile(r'\b('+'|'.join(map(re.escape,vs))+r')\b');lim=3000 if top else 600
        dl=lim/111200;dn=dl/math.cos(math.radians(h['la']));c=[]
        for y in range(int((h['la']-dl)*50),int((h['la']+dl)*50)+1):
            for x in range(int((h['lo']-dn)*50),int((h['lo']+dn)*50)+1):
                for la,lo,p,t in g.get((y,x),()):
                    m=rx.search(p)
                    if not m: continue
                    if UIT.search((p[:m.start()]+' '+p[m.end():])): continue
                    d=math.hypot((la-h['la'])*111200,(lo-h['lo'])*111200*math.cos(math.radians(h['la'])))
                    if d>lim: continue
                    rest=re.sub(r'\b(panoramio|\d+m?|[a-z]|im|in|winter|sommer|gipfel|summit|cross|of|the|gipfelkreuz|hiver|panorama|jpg)\b','',p[:m.start()]+' '+p[m.end():])
                    extra=len(re.sub(r'\s+',' ',rest).strip())
                    if extra>(16 if top else 30) or FOUT2.search(p): continue
                    # top: liefst van een afstandje; hut: liefst van dichtbij; naam vooraan en korte titel
                    s=extra/40+(m.start()>3)*1.0+((d<120)*1.2+d/3000 if top else d/300)
                    c.append((s,round(d),t))
        if c: out[h['i']]=[(t,d) for s,d,t in sorted(c)[:4]]
json.dump(out,open('/tmp/w/foto/k2.json','w'),ensure_ascii=False)
print('hutten',sum(i[0]!='p' for i in out),'toppen',sum(i[0]=='p' for i in out))
