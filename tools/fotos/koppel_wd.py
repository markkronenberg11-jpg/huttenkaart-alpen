# Koppel hutten en toppen aan een foto via Wikidata (P18) en Wikipedia (hoofdafbeelding).
# Invoer: /tmp/w/foto/wd*.json (SPARQL), wp.json. Uitvoer: /tmp/w/foto/k1.json {id: {f, q, hoe}}
import json,re,math,unicodedata,difflib,glob,urllib.parse
R='/home/user/huttenkaart-alpen/'
W={}
for fn in glob.glob('/tmp/w/foto/wd*.json'):
    for x in json.load(open(fn)):
        q=x['h']['value'].rsplit('/',1)[1]; m=re.match(r'Point\(([-\d.]+) ([-\d.]+)\)',x['coord']['value'])
        if not m: continue
        e=W.setdefault(q,dict(q=q,n=x.get('hLabel',{}).get('value',''),lo=float(m[1]),la=float(m[2]),f=[],osm=set(),e=None))
        f=urllib.parse.unquote(x['img']['value'].rsplit('/',1)[1]).replace('_',' ')
        if f not in e['f']: e['f'].append(f)
        if 'osm' in x: e['osm'].add(x['osm']['value'])
        if 'ele' in x and e['e'] is None and x['ele']['type']=='literal': e['e']=float(x['ele']['value'])
SL=re.compile(r'\.(svg|png|gif|pdf|tiff?|webm|og[gv])$|\b(karte|map|mappa|carte|logo|wappen|stemma|plan|schema|diagram|tour de france|stempel|briefmarke|postkarte|ansichtskarte)\b',re.I)
def nm(s):
    s=unicodedata.normalize('NFKD',s.replace('ß','ss')).encode('ascii','ignore').decode().lower()
    s=re.sub(r'\b(rifugio|refuge|cabane|capanna|chamanna|camona|berghutte|schutzhutte|berggasthaus|berghaus|bivacco|bivouac|biwak|rif|sac|cas|cai|dav|sat|monte|mont|piz|pizzo|cima|punta|pointe|aiguille|tete|monte)\b',' ',s)
    s=re.sub(r'(huette|hutte|haus)\b','',s)
    return re.sub(r'[^a-z0-9]','',s)
def dist(a,b): return math.hypot((a['la']-b['la'])*111200,(a['lo']-b['lo'])*111200*math.cos(math.radians(a['la'])))
grid={}
for w in W.values(): grid.setdefault((round(w['la']*50),round(w['lo']*50)),[]).append(w)
osm={o:w for w in W.values() for o in w['osm']}
wp=json.load(open('/tmp/w/foto/wp.json'))
# Een hut krijgt geen foto van de pas of berg waar hij naar genoemd is.
HUT=re.compile(r'h[üu]e?tt|haus|rifug|refug|caban|cap?ann|bivac|bivou|biwak|chalet|dom\b|ko[cč]a|alm\b|alpe?\b|berghotel|gasthof|hotel|schirm|baita|casera|malga|gîte|abri|camona|chamon?na|heim|hospi|schutz|lodge|auberge|restaurant|ricov|hut\b|shelter|baraque',re.I)
def ishut(h,label,titel,d): return bool(HUT.search(label) or HUT.search(titel) or (d<300 and label.lower() in (h['n'].lower(),'')) or (d<20 and nm(label)==nm(h['n']) and not re.search(r'pass|monte|berg|spitze|höllenstein',label,re.I)))
out={};tel={}
def zet(h,f,q,hoe,d):
    f=[x for x in f if not SL.search(x)]
    if h['i'][0]!='p': f=[x for x in f if ishut(h,W[q]['n'] if q in W else '',x,d)]
    if not f: return False
    out[h['i']]=dict(f=f[0],q=q,hoe=hoe,d=round(d)); tel[hoe]=tel.get(hoe,0)+1; return True
for fn,top in(('huts.json',0),('peaks.json',1)):
    for h in json.load(open(R+fn)):
        if h.get('img')==1: continue  # had al een foto (Tirol)
        c=wp.get(h['i']);lim=1500 if top else 700
        if c:
            w=W.get(c['q'])
            if w and dist(h,w)<lim and zet(h,w['f'],w['q'],'wikipedia+wikidata',dist(h,w)): continue
            if c.get('f') and c.get('c',{}).get('lat') is not None:
                d=dist(h,dict(la=c['c']['lat'],lo=c['c']['lon']))
                if d<lim and zet(h,[c['f'].replace('_',' ')],c['q'],'wikipedia',d): continue
        w=osm.get(h['i'][1:]) if h['i'][0] in 'np' else None
        if w and dist(h,w)<lim and zet(h,w['f'],w['q'],'osm-id',dist(h,w)): continue
        gy,gx=round(h['la']*50),round(h['lo']*50);best=None
        for dy in(-1,0,1):
            for dx in(-1,0,1):
                for w in grid.get((gy+dy,gx+dx),[]):
                    d=dist(h,w); a,b=nm(h['n']),nm(w['n'])
                    if not a or not b: continue
                    s=1.0 if a==b else difflib.SequenceMatcher(None,a,b).ratio()
                    if top: ok=((d<150 and s>.6)or(d<600 and s>.85)or(d<1200 and s==1)) and (w['e'] is None or abs(w['e']-h['e'])<60)
                    else: ok=(d<150 and s>.5)or(d<700 and s>.8)
                    if ok and (best is None or (s<.99,d)<best[0]): best=((s<.99,d),w)
        if best: zet(h,best[1]['f'],best[1]['q'],'naam+plek',best[0][1])
json.dump(out,open('/tmp/w/foto/k1.json','w'),ensure_ascii=False)
print(len(W),tel,'hutten',sum(i[0]!='p' for i in out),'toppen',sum(i[0]=='p' for i in out))
