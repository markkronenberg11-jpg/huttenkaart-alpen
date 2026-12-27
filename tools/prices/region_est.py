import json,re,statistics,collections
H={h['i']:h for h in json.load(open('/tmp/w/site2/huts.json'))};P=json.load(open('/tmp/w/site2/prices.json'))
def num(p):
    m=re.search(r'(\d{1,3}(?:[.,]\d{1,2})?)',p or '')
    return float(m.group(1).replace(',','.')) if m else None
def hutvals(pr,cat,lo,hi):
    v=[]
    for x in pr['c'].get(cat,[]):
        if x.get('k'): continue
        n=num(x.get('p'))
        if n and lo<=n<=hi: v.append(n)
    return statistics.median(v) if v else None
R=collections.defaultdict(lambda:collections.defaultdict(list));C=collections.defaultdict(lambda:collections.defaultdict(list))
for k,pr in P.items():
    h=H[k]
    for cat,lo,hi in (('lager',10,120),('hp',30,200)):
        v=hutvals(pr,cat,lo,hi)
        if v: R[h['r']][cat].append(v); C[h['c']][cat].append(v)
def rng(L):
    if len(L)<6: return None
    q=statistics.quantiles(L,n=4); return [round(q[0]/5)*5,round(q[2]/5)*5,len(L)]
out={'r':{},'c':{}}
for key,S,dst in (('r',R,out['r']),('c',C,out['c'])):
    for g,d in S.items():
        e={cat:rng(L) for cat,L in d.items() if rng(L)}
        if e: dst[g]=e
json.dump(out,open('/tmp/w/site2/est.json','w'),ensure_ascii=False)
print(json.dumps(out,ensure_ascii=False,indent=0)[:2500])
