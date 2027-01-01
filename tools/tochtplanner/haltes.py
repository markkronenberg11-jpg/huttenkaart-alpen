# Kiest begin- en eindpunten in het dal voor de willekeurige tochten, en schat de bustijd ertussen.
# 1) python3 tools/tochtplanner/haltes.py kandidaten   -> /tmp/w/tocht/kand.json   (haltes, stations en parkeerplaatsen bij hutten)
#    node tools/tochtplanner/dal.js kies               -> /tmp/w/tocht/kies_*.json (hoe lang lopen van elke hut naar die punten)
# 2) python3 tools/tochtplanner/haltes.py kies         -> /tmp/w/tocht/punten.json (de gekozen punten met naam en bustijden)
#    node tools/tochtplanner/dal.js lopen              -> /tmp/w/tocht/dal_*.json  (de wegen zelf)
# 3) node tools/tochtplanner/inpakken.js               -> proef/willekeurige-tocht/d/   (eerst: python3 tools/tochtplanner/dalmasker.py)
#    node tools/tochtplanner/rang.js                   -> in welke vakken tochten te vinden zijn, per niveau
import collections,glob,json,math,os,pickle,re,sys
import numpy as np
from scipy.spatial import cKDTree
W='/tmp/w/tocht/';os.makedirs(W,exist_ok=True)
K=math.cos(math.radians(46.5));xy=lambda p:np.column_stack([np.asarray([q[1] for q in p])*111320*K,np.asarray([q[0] for q in p])*110540])
huts=json.load(open('huts.json'));info=json.load(open('info.json'))
slaap=[h for h in huts if h.get('k')!='b' and info.get(h['i'],{}).get('c') not in('z','g','s','o')]
def lees():
    D=[pickle.load(open(f,'rb')) for f in sorted(glob.glob('/tmp/w/data/ov_*.pkl'))];return D
if sys.argv[1]=='kandidaten':
    D=lees();H={};lid={}
    for d in D:
        for h in d['halte']:H[h[0]]=h
        geen={k for k,r in d['lijn'].items() if re.search(r'shuttle|taxi|navetta|navette|\bski|flixbus|rufbus|nightliner',r,re.I)} # geen gewone lijnbus
        for n,(p,v) in d['lid'].items():
            v=[x for x in v if x not in geen]
            if not v:continue
            q=lid.setdefault(n,(p,set()));q[1].update(v)
    H=list(H.values());X=xy([(h[2],h[3]) for h in H]);L=list(lid.values());lijn=[set() for _ in H]
    # lijnen van een halte: punten van de lijn binnen 60 m (station: 250 m)
    T=cKDTree(xy([p for p,_ in L]))
    for i,h in enumerate(H):
        for j in T.query_ball_point(X[i],250 if h[4] else 60):lijn[i]|=L[j][1]
    hut=cKDTree(xy([(h['la'],h['lo']) for h in slaap]));dicht=hut.query(X)[0]<9500
    # haltes binnen 350 m samen: station eerst, dan de halte met de meeste lijnen
    o=sorted((i for i in range(len(H)) if dicht[i]),key=lambda i:(-H[i][4],-len(lijn[i]),not H[i][1]));B=cKDTree(X);weg=set();uit=[]
    for i in o:
        if i in weg:continue
        g=[j for j in B.query_ball_point(X[i],350)];weg.update(g);l=set().union(*(lijn[j] for j in g))
        if not l and not H[i][4]:continue # geen buslijn bekend: meestal opgeheven of een taxi naar een alm
        uit.append(dict(la=H[i][2],lo=H[i][3],n=H[i][1],s='t' if H[i][4] else 'b',l=sorted(l)))
    P=json.load(open('parking.json'));a=b=0;pk=[]
    for i in range(len(P['f'])):
        a+=P['d'][2*i];b+=P['d'][2*i+1]
        if int(P['f'][i])>=3:pk.append((a/1e5,b/1e5,P['n'].get(str(i),''),P['c'].get(str(i),0)))
    XP=xy(pk);ok=hut.query(XP)[0]<9500;T=cKDTree(XP);weg=set()
    for i in sorted((i for i in range(len(pk)) if ok[i]),key=lambda i:(not pk[i][2],-pk[i][3])):
        if i in weg:continue
        weg.update(T.query_ball_point(XP[i],350));uit.append(dict(la=pk[i][0],lo=pk[i][1],n=pk[i][2],s='p',l=[]))
    json.dump(uit,open(W+'kand.json','w'),ensure_ascii=False);print(collections.Counter(u['s'] for u in uit),len(slaap),'hutten; met een lijn:',sum(bool(u['l']) for u in uit))
else:
    C=json.load(open(W+'kand.json'));XC=xy([(c['la'],c['lo']) for c in C]);stem=collections.Counter();geen=0
    for f in glob.glob(W+'kies_*.json'):
        for hid,l in json.load(open(f)).items():
            l=sorted(l,key=lambda q:q[1]);ov=[q for q in l if C[q[0]]['s']!='p'];pk=[q for q in l if C[q[0]]['s']=='p'];geen+=not l;nu=[]
            for i,t in ov: # de snelste haltes, ver genoeg uit elkaar: zo krijgt een hut ook haltes in een ander dal
                if len(nu)>=4 or t>min(6,max(ov[0][1]*1.8,ov[0][1]+1.5)):break
                if all(np.hypot(*(XC[i]-XC[j]))>2000 for j in nu):nu.append(i);stem[i]+=3-min(2,len(nu)-1)
            # en de twee dichtstbijzijnde parkeerplaatsen: die liggen vaak hoger dan de bus, dus dan loop je minder door het dal
            np_=[]
            for i,t in pk:
                if len(np_)>=2 or t>4:break
                if all(np.hypot(*(XC[i]-XC[j]))>1500 for j in np_):np_.append(i);stem[i]+=2
    S=[];T=cKDTree(XC);weg=set()
    for i,_ in sorted(stem.items(),key=lambda q:-q[1]):
        if i in weg:continue
        S.append(i)
        for j in T.query_ball_point(XC[i],700):
            if (C[j]['s']=='p')==(C[i]['s']=='p'):weg.add(j)
    D=lees();PL=list({(p[0],round(p[1],3),round(p[2],3)):p for d in D for p in d['plaats']}.values());TP=cKDTree(xy([(p[1],p[2]) for p in PL]));R={'city':2500,'town':2000,'village':1500,'suburb':900,'hamlet':700}
    def naam(c):
        q=xy([(c['la'],c['lo'])])[0];b=None
        for j in TP.query_ball_point(q,2500):
            d=np.hypot(*(xy([(PL[j][1],PL[j][2])])[0]-q))/R[PL[j][3]]
            if d<1 and(b is None or d<b[0]):b=(d,PL[j][0])
        pl=b[1] if b else '';n=c['n'].strip();kort=lambda v:v.split(' - ')[0].split('/')[0].split(' im ')[0].split(' in ')[0].lower()
        if c['s']=='p' and not n:
            if not pl:d,j=TP.query(q);pl=PL[j][0] if d<6000 else ''
            return 'Parkeerplaats'+(' bij '+pl if pl else '')
        if n and any(len(kort(PL[j][0]))>3 and kort(PL[j][0]) in n.lower() for j in TP.query_ball_point(q,3000)):return n
        if not n:return pl or 'Halte'
        return n if not pl or pl.split(' - ')[0].split('/')[0].lower() in n.lower() else pl+', '+n
    U=[dict(i=f'h{k}',n=naam(C[i]),la=round(C[i]['la'],5),lo=round(C[i]['lo'],5),s=C[i]['s'],b={}) for k,i in enumerate(S)]
    # afstand over de weg tussen haltes die hooguit 28 km uit elkaar liggen; bustijd = 5 min + 30 km/u
    from scipy.sparse import csr_matrix;from scipy.sparse.csgraph import dijkstra
    Q={};rij=[];kol=[];gew=[];pos=[]
    for d in D:
        for w in d['weg']:
            v=None
            for n in w:
                k=Q.get(n)
                if k is None:k=Q[n]=len(pos);pos.append(d['P'][n])
                if v is not None:rij.append(v);kol.append(k);p,q=pos[v],pos[k];gew.append(max(.1,math.hypot((p[0]-q[0])*110540,(p[1]-q[1])*111320*math.cos(math.radians(p[0])))))
                v=k
    N=len(pos);G=csr_matrix((gew,(rij,kol)),shape=(N,N));TW=cKDTree(xy(pos));ovi=[k for k,i in enumerate(S) if C[i]['s']!='p'];dd,nn=TW.query(XC[[S[k] for k in ovi]]);print(N,'wegpunten',len(S),'punten',len(ovi),'haltes; te ver van de weg',int((dd>400).sum()),'; hutten zonder punt',geen,flush=True)
    ok=dd<=400
    for s in range(0,len(ovi),40):
        A=dijkstra(G,directed=False,indices=nn[s:s+40],limit=28000)[:,nn]
        for x in range(A.shape[0]):
            a=s+x
            if not ok[a]:continue
            for b in np.nonzero(np.isfinite(A[x]))[0]:
                if b==a or not ok[b]:continue
                recht=bool(set(C[S[ovi[a]]]['l'])&set(C[S[ovi[b]]]['l'])) # dezelfde lijn; anders 20 min erbij voor overstappen
                m=int(round((5+A[x][b]/500+(0 if recht else 20))/5)*5)
                if m<=60:U[ovi[a]]['b'][f'h{ovi[b]}']=[m,int(recht)]
    json.dump(U,open(W+'punten.json','w'),ensure_ascii=False);n=sum(len(u['b']) for u in U);print(collections.Counter(u['s'] for u in U),n,'paren, met rechtstreekse lijn',sum(v[1] for u in U for v in u['b'].values()))
