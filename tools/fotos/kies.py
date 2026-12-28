# Kies per hut/top de definitieve foto: vrije licentie, geen kaart of tekening, groot genoeg, elke foto één keer.
import json,re
VRIJ=re.compile(r'^(cc0|cc[ -]by([ -]sa)?[ -]?\d|cc[ -]by([ -]sa)?$|public domain|pd\b|attribution|fal|free art|copyrighted free use|no restrictions|ogl|dl-de)',re.I)
FOUT=re.compile(r'\b(karte|landkarte|map|mappa|carte topo\w*|logo|wappen|stemma|diagram|schema|stempel|briefmarke|postkarte|ansichtskarte|gemälde|painting|zeichnung|aquarell|lithogra\w*|holzstich|kupferstich|gravure|relief)\b',re.I)
# Titels waarbij de naam alleen de plek is waar de foto gemaakt is, of waar iets anders op staat (alleen voor locatie-foto's).
ANDERS=re.compile(r"guidepost|fingerpost|signpost|wegweiser|\bborne\b|pannello|tabelle|libro di|railway|cows|cannon|stambecco|steinbock|astern|grenzstein|gazex|flight|felssturz|trincee|discus|deviazione|limite|elselicka|pecore|hallway|ferchen|triglav|wanderweg|next to|\be5\b|skitour|aufstieg|scorcio|\brast\b|-messe|lontananza|chiesetta",re.I)
def plek(n,t):
    i=t.lower().find(n.split(' - ')[0].split(' / ')[0].lower())
    return bool(ANDERS.search(t) or (i>0 and re.search(r"(\bvon|\bda|\bdal|\bvista|@)\s*$",t[:i],re.I)))
def goed(x):
    return bool(x and x['mime']=='image/jpeg' and x['th'] and x['w']>=350 and x['h']>=250 and .5<x['w']/x['h']<3
        and VRIJ.match(x['l']) and not FOUT.search(x['t']) and (x['a'] or re.match('cc0|public|pd|no rest',x['l'],re.I)))
def kies(stat=None):
    L=lambda n:json.load(open('/tmp/w/foto/'+n))
    k1,k2,info=L('k1.json'),L('k2.json'),L('info.json')
    weg=set(json.load(open('/home/user/huttenkaart-alpen/tools/fotos/afgekeurd.json')))  # met de hand afgekeurd: "id" of "id|titel"
    N={x['i']:x['n'] for f in('huts.json','peaks.json') for x in json.load(open('/home/user/huttenkaart-alpen/'+f))}
    out={};used={}
    kand=[(v['d'],i,[v['f']]) for i,v in k1.items()]+[(10**6+v[0][1],i,[t for t,_ in v]) for i,v in k2.items()]
    for d,i,fs in sorted(kand):
        if i in weg: continue
        for f in fs:
            x=info.get(f.replace('_',' '))
            if not x or i+'|'+x['t'] in weg or not goed(x) or (d>=10**6 and plek(N[i],x['t'])) or x['t'] in used: continue
            out[i]=x;used[x['t']]=i;break
    return out
if __name__=='__main__':
    o=kies();print('hutten',sum(i[0]!='p' for i in o),'toppen',sum(i[0]=='p' for i in o))
