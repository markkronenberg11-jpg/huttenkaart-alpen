import osmium,sys,json,re
RX=re.compile(r'Oberwalder|Südwiener|Bochumer|Kelchalm|Simms|Hochwildehaus|Hamburger (Ski|Schi)|Innergschl|Klausenhütte|Hofmannshütte|Rifflerhütte|Tauernhaus Ferleiten|Schatzl|Versailhaus|Baumgartnerhaus|Kellerjoch|Tauernhaus|Pinnisalm|Säulinghaus|Köglerhütte|Kögler|Firsthütte|Bürklehütte|Pasterzenhaus|Bielefelder|Prager Hütte|Reedsee|Salesen|Weißgerber|Mutschlechner|Außergrund|Rainer-?Hütte|Kagring|Stockerhütte|Lippitt|Bacher.H|Wenneralm|Verbeil|Venedigerhaus',re.I)
o=[]
class H(osmium.SimpleHandler):
    def f(s,x,k,la,lo):
        t=dict(x.tags);tu=t.get('tourism');n=' '.join(t.get(a,'') for a in('name','alt_name','old_name','official_name'))
        if (k=='r' and (tu or t.get('amenity') in('restaurant','shelter'))) or (tu in('alpine_hut','wilderness_hut') and 'name' not in t) or (RX.search(n) and not t.get('highway') and not t.get('natural') and (t.get('building') or tu or t.get('amenity') or t.get('historic') or t.get('ruins') or 'hut' in str(t))):
            o.append(dict(i=k+str(x.id),la=la,lo=lo,t=t))
    def node(s,n):
        if len(n.tags):s.f(n,'n',n.location.lat,n.location.lon)
    def way(s,w):
        if len(w.tags) and not w.tags.get('highway'):
            c=[(p.lat,p.lon) for p in w.nodes if p.location.valid()]
            if c:s.f(w,'w',sum(a for a,_ in c)/len(c),sum(b for _,b in c)/len(c))
    def relation(s,r):
        if r.tags.get('type')=='multipolygon' and r.tags.get('tourism'):
            m=[a.ref for a in r.members if a.type=='w'];s.f(r,'r',None,None);o[-1]['m']=m if o else 0
H().apply_file(sys.argv[1],locations=True,idx='flex_mem')
# plaats van relaties: middelpunt van de eerste weg
nodig={m for x in o for m in x.get('m',[])}
if nodig:
    P={}
    class W(osmium.SimpleHandler):
        def way(s,w):
            if w.id in nodig:
                c=[(p.lat,p.lon) for p in w.nodes if p.location.valid()]
                if c:P[w.id]=(sum(a for a,_ in c)/len(c),sum(b for _,b in c)/len(c))
    W().apply_file(sys.argv[1],locations=True,idx='flex_mem')
    for x in o:
        for m in x.pop('m',[]):
            if m in P:x['la'],x['lo']=P[m];break
json.dump(o,open(sys.argv[2],'w'),ensure_ascii=False);print(sys.argv[1],len(o))
