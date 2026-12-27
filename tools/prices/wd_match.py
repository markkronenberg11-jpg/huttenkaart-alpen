import json,re,math,unicodedata,difflib
H=json.load(open('/tmp/w/site2/huts.json'))
D=json.load(open('/tmp/w/wd/all.json'))
W={}
for x in D:
    q=x['h']['value'].rsplit('/',1)[1]
    m=re.match(r'Point\(([-\d.]+) ([-\d.]+)\)',x['coord']['value'])
    if not m: continue
    e=W.setdefault(q,dict(q=q,n=x.get('hLabel',{}).get('value',''),lo=float(m[1]),la=float(m[2]),web=None,op=None))
    if 'web' in x and not e['web']: e['web']=x['web']['value']
    o=(x.get('opLabel') or x.get('ownLabel') or {}).get('value')
    if o and not re.match(r'Q\d+$',o) and not e['op']: e['op']=o
def nm(s):
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
    s=re.sub(r'\b(rifugio|refuge|cabane|capanna|chamanna|huette|hutte|haus|bivacco|rif|sac|cai|dav)\b',' ',s.replace('ü','u'))
    return re.sub(r'[^a-z0-9]','',s)
grid={}
for w in W.values(): grid.setdefault((round(w['la']*50),round(w['lo']*50)),[]).append(w)
def near(h):
    gy,gx=round(h['la']*50),round(h['lo']*50);best=None
    for dy in(-1,0,1):
        for dx in(-1,0,1):
            for w in grid.get((gy+dy,gx+dx),[]):
                d=math.hypot((w['la']-h['la'])*111000,(w['lo']-h['lo'])*111000*math.cos(math.radians(h['la'])))
                sim=difflib.SequenceMatcher(None,nm(h['n']),nm(w['n'])).ratio()
                ok=(d<150 and sim>0.4) or (d<700 and sim>0.75)
                if ok and (best is None or d<best[0]): best=(d,w)
    return best[1] if best else None
M={};used=set()
for h in H:
    w=near(h)
    if w and w['q'] not in used: M[h['i']]=w; used.add(w['q'])
json.dump({k:dict(q=v['q'],web=v['web'],op=v['op']) for k,v in M.items()},open('/tmp/w/wd/match.json','w'),ensure_ascii=False)
print('matched',len(M),'new op',sum(1 for h in H if h['i'] in M and not h.get('op') and M[h['i']]['op']),'new web',sum(1 for h in H if h['i'] in M and not h.get('w') and M[h['i']]['web']))
