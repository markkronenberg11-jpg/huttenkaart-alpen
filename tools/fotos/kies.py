# Kies per hut/top de definitieve foto: vrije licentie, geen kaart of tekening, groot genoeg, elke foto één keer.
import json,re
VRIJ=re.compile(r'^(cc0|cc[ -]by([ -]sa)?[ -]?\d|cc[ -]by([ -]sa)?$|public domain|pd\b|attribution|fal|free art|copyrighted free use|no restrictions|ogl|dl-de)',re.I)
FOUT=re.compile(r'\b(karte|landkarte|map|mappa|carte topo\w*|logo|wappen|stemma|diagram|schema|stempel|briefmarke|postkarte|ansichtskarte|gemälde|painting|zeichnung|aquarell|lithogra\w*|holzstich|kupferstich|gravure|relief)\b',re.I)
def goed(x):
    return bool(x and x['mime']=='image/jpeg' and x['th'] and x['w']>=350 and x['h']>=250 and .5<x['w']/x['h']<3
        and VRIJ.match(x['l']) and not FOUT.search(x['t']) and (x['a'] or re.match('cc0|public|pd|no rest',x['l'],re.I)))
def kies(stat=None):
    L=lambda n:json.load(open('/tmp/w/foto/'+n))
    k1,k2,info=L('k1.json'),L('k2.json'),L('info.json')
    try: weg=set(L('afgekeurd.json'))
    except FileNotFoundError: weg=set()
    out={};used={}
    kand=[(v['d'],i,[v['f']]) for i,v in k1.items()]+[(10**6+v[0][1],i,[t for t,_ in v]) for i,v in k2.items()]
    for d,i,fs in sorted(kand):
        for f in fs:
            x=info.get(f.replace('_',' '))
            if not x or i+'|'+x['t'] in weg or not goed(x) or x['t'] in used: continue
            out[i]=x;used[x['t']]=i;break
    return out
if __name__=='__main__':
    o=kies();print('hutten',sum(i[0]!='p' for i in o),'toppen',sum(i[0]=='p' for i in o))
