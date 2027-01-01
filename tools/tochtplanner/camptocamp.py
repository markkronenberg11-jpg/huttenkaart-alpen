# Gletsjer- en klimroutes van Camptocamp (https://www.camptocamp.org) als extra verbindingen tussen hutten, voor T5 en T6.
# De lijnen van 'routes' vallen onder ODbL en CC BY-SA (artikel 106728 op die site), dus altijd met bronvermelding. 'Outings' niet gebruiken: die zijn CC BY-NC-ND.
# python3 tools/tochtplanner/camptocamp.py ophalen   -> /tmp/w/c2c/lijst.json en /tmp/w/c2c/r/<id>.json (rustig aan; wat er al is, blijft staan)
# python3 tools/tochtplanner/camptocamp.py routes    -> /tmp/w/tocht/c2c.json (verbindingen) en
#                                                       c2c_top.json (topdagen F tot en met AD+ en wegen naar hoge hutten), daarna inpakken.js
# Verbindingen tussen hutten: alleen F tot en met PD+ en wandelroutes T2 tot T6. Topdagen: alleen routes met een graad van F tot en met AD+; zonder graad raden we niet. De lijnen worden gekoppeld aan de routes uit routes.json.
import glob,heapq,json,math,os,re,subprocess,sys,time
import numpy as np
W='/tmp/w/c2c/';LIJST=[(5.3,43.6,7.7,45.3),(5.5,45.3,7.1,46.5),(6.8,45.8,8.5,47.3),(7.1,45.2,10.2,46),(8.5,45.8,10.5,47.7),(10.2,45.6,12.6,47.7),(12.6,46,16.3,48.2)];DX,DY,RAND=.5,.35,.14  # per blok van 0,5 x 0,35 graad rekenen, met een rand eromheen zodat tochten over de grens van een blok blijven bestaan
GRAAD={'F':5,'F+':6,'PD-':6,'PD':6,'PD+':6,'AD-':6,'AD':6,'AD+':6};RANG=['F','F+','PD-','PD','PD+','AD-','AD','AD+'];BAND={'F':1,'P':4,'A':7};TRAAG={'F':1.25,'P':1.4,'A':1.7}
def haal(u):
    r=subprocess.run(['curl','-s','-f','-m','25','-A','hut-map-builder/0.1 (personal project)','https://api.camptocamp.org/'+u],capture_output=True,text=True);time.sleep(.3)
    return json.loads(r.stdout) if r.returncode==0 else None
def ophalen():
    """Alle klim-, gletsjer- en zware wandelroutes (T4 tot T6) met een lijn, binnen 8 km van een hut boven 1300 m."""
    from concurrent.futures import ThreadPoolExecutor
    m=lambda lo,la:(lo*111319.49,math.log(math.tan(math.pi/4+math.radians(la)/2))*6378137);O={};os.makedirs(W+'r',exist_ok=True)
    P=[(h['la'],h['lo']) for h in json.load(open('huts.json')) if (h.get('e') or 0)>=1300];t=0
    for a,b,c,d in LIJST:
        (x,y),(X,Y)=m(a,b),m(c,d)
        for act in('mountain_climbing','snow_ice_mixed','hiking&hrat=T4,T6'):
            off=0
            while True:
                r=haal(f'routes?act={act}&bbox={x:.0f},{y:.0f},{X:.0f},{Y:.0f}&limit=100&offset={off}')
                if r is None:t+=1;assert t<20,'te veel fouten';time.sleep(5);continue
                off+=100
                for q in r['documents']:
                    if not q['geometry'].get('has_geom_detail'):continue
                    e,n=json.loads(q['geometry']['geom'])['coordinates'][:2];la=math.degrees(2*math.atan(math.exp(n/6378137))-math.pi/2);lo=e/111319.49
                    if any(abs(u-la)<.075 and abs(v-lo)<.105 for u,v in P):O[str(q['document_id'])]=1
                if off>=r['total'] or not r['documents']:break
        print((a,b,c,d),len(O),flush=True)
    json.dump(O,open(W+'lijst.json','w'));mis=[]
    def een(i):
        f=f'{W}r/{i}.json'
        if not os.path.exists(f) and len(mis)<50:
            d=haal(f'routes/{i}')
            if d:json.dump(d,open(f,'w'))
            else:mis.append(i);time.sleep(5)
    with ThreadPoolExecutor(3) as P:list(P.map(een,O))
    print(len(O),'routes,',len(glob.glob(W+'r/*.json')),'opgehaald,',len(mis),'mislukt: nog eens draaien als dit niet 0 is')
def routes():
    """Reken per blok, vier tegelijk, en voeg samen. Een verbinding of topdag hoort bij het blok van de hut waar hij begint."""
    from multiprocessing import Pool
    hut={(math.floor(h['lo']/DX),math.floor(h['la']/DY)) for h in json.load(open('huts.json')) if (h.get('e') or 0)>=1300};per={}
    for f in sorted(glob.glob(W+'r/*.json')):
        g=json.loads(json.load(open(f))['geometry']['geom_detail']);p=[q for l in(g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']]) for q in l]
        lo=[q[0]/111319.49 for q in p];la=[math.degrees(2*math.atan(math.exp(q[1]/6378137))-math.pi/2) for q in p]
        for x in range(math.floor((min(lo)-RAND)/DX),math.floor((max(lo)+RAND)/DX)+1):
            for y in range(math.floor((min(la)-RAND)/DY),math.floor((max(la)+RAND)/DY)+1):
                if (x,y) in hut:per.setdefault((x,y),[]).append(f)
    kies=[tuple(map(int,a.split('_'))) for a in sys.argv[2:]];os.makedirs(W+'blok',exist_ok=True);T0=time.time()
    with Pool(4,maxtasksperchild=1) as P:
        for k in P.imap_unordered(blok,sorted([(k,v) for k,v in per.items() if not kies or k in kies],key=lambda q:-len(q[1])),1):print(round(time.time()-T0),'s',k,flush=True)
    uit={};top=[];weg=[]
    for f in sorted(glob.glob(W+'blok/*.json')):
        d=json.load(open(f));top+=d['top'];weg+=d['weg']
        for r in d['uit']:uit.setdefault(tuple(sorted((r['a'],r['b']))),r)
    json.dump(list(uit.values()),open('/tmp/w/tocht/c2c.json','w'));json.dump(dict(top=top,weg=weg),open('/tmp/w/tocht/c2c_top.json','w'))
    print(len(per),'blokken,',len(uit),'verbindingen tussen hutten,',len(top),'topdagen,',len({(d['top'],d['te']) for d in top}),'toppen,',len({d['a'] for d in top}),'hutten,',len(weg),'wegen naar hutten')
def blok(job):
    (bx,by),files=job;x0,y0=bx*DX,by*DY;kern=lambda la,lo:x0<=lo<x0+DX and y0<=la<y0+DY
    from PIL import Image
    from scipy.spatial import cKDTree
    KX=111320*math.cos(math.radians(y0+DY/2));KY=110540;TG={}
    def hoogte(la,lo):
        r=math.radians(la);x=(lo+180)/360*2048;y=(1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*2048;k=(int(x),int(y))
        if k not in TG:
            f='/tmp/w/tegels/d11_%d_%d'%k;TG[k]=None
            if os.path.exists(f) and os.path.getsize(f):
                p=np.asarray(Image.open(f).convert('RGB')).astype(float);TG[k]=p[...,0]*256+p[...,1]+p[...,2]/256-32768
        t=TG[k]
        if t is None:return None
        n=t.shape[0];return float(t[min(n-1,int((y-k[1])*n)),min(n-1,int((x-k[0])*n))])
    def plat(a):
        o=[];x=y=0
        for i in range(0,len(a),2):x+=a[i];y+=a[i+1];o.append((x/1e5,y/1e5))
        return o
    # gletsjers uit onze eigen vectortegels, want bij veel routes staat niet dat je een gletsjer oversteekt
    import mapbox_vector_tile as mvt,gzip
    from shapely.geometry import shape,Point
    from shapely.prepared import prep
    GT={}
    def ijs(la,lo):
        r=math.radians(la);x=(lo+180)/360*4096;y=(1-math.log(math.tan(r)+1/math.cos(r))/math.pi)/2*4096;k=(int(x),int(y))
        if k not in GT:
            f='o/12/%d/%d.pbf'%k;GT[k]=([],4096)
            if os.path.exists(f):
                b=open(f,'rb').read();b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b;l=mvt.decode(b,default_options={'y_coord_down':True}).get('glacier')
                if l:GT[k]=([prep(shape(q['geometry']).buffer(0)) for q in l['features'] if 'Polygon' in q['geometry']['type']],l['extent'])
        G,X_=GT[k];p=Point((x-k[0])*X_,(y-k[1])*X_);return any(g.contains(p) for g in G)
    H={h['i']:h for h in json.load(open('huts.json'))};inb=lambda la,lo:x0-RAND<lo<x0+DX+RAND and y0-RAND<la<y0+DY+RAND
    N={};XY=[];EL=[];BU=[];SOORT=[]  # knoop per vakje van 10 m
    def knoop(la,lo,s):
        k=(round(la*KY/10),round(lo*KX/10),s)
        if k not in N:
            h=hoogte(la,lo)
            if h is None:return None
            N[k]=len(XY);XY.append((la*KY,lo*KX));EL.append(h);BU.append([]);SOORT.append(s)
        return N[k]
    def lijn(g,s,eig):
        v=None;kn=[]
        for (a,b),(c,d) in zip(g,g[1:]):
            n=max(1,math.ceil(math.hypot((a-c)*KY,(b-d)*KX)/30))
            for j in range(n+1):
                u=knoop(a+(c-a)*j/n,b+(d-b)*j/n,s)
                if u is not None and v is not None and u!=v:BU[v].append((u,eig));BU[u].append((v,eig))
                if u is not None and(not kn or kn[-1]!=u):kn.append(u)
                v=u
        return kn
    oud={};RR=json.load(open('routes.json'))
    for r in RR:
        if inb(H[r['a']]['la'],H[r['a']]['lo']) or inb(H[r['b']]['la'],H[r['b']]['lo']):
            oud[r['a'],r['b']]=oud[r['b'],r['a']]=r;lijn(plat(r['g']),0,('o',r['T'],r.get('gl',0),r.get('vf',0),r.get('unk',0),None,None))
    # ook de wegen uit het dal, om van de hoge hutten beneden te komen
    for f in glob.glob('/tmp/w/tocht/dal_*.json'):
        if not all(abs(a-b)<2 for a,b in zip(map(int,re.findall(r'\d+',os.path.basename(f))),(bx,by))):continue
        for r in json.load(open(f)):
            if r['b'] in H and inb(H[r['b']]['la'],H[r['b']]['lo']):lijn(r['g'],0,('o',r['T'],r.get('gl',0),r.get('vf',0),r.get('unk',0),None,None))
    met=0;TOP=[]
    for f in files:
        d=json.load(open(f));gr=d.get('global_rating');hr=d.get('hiking_rating')
        if gr:
            if gr not in GRAAD:continue
            T=GRAAD[gr]
        elif hr in('T2','T3','T4','T5','T6'):T=int(hr[1])
        else:continue
        gl=int((d.get('glacier_gear')or 'no')!='no');g=json.loads(d['geometry']['geom_detail']);ok=False
        for l in(g['coordinates'] if g['type']=='MultiLineString' else [g['coordinates']]):
            p=[(math.degrees(2*math.atan(math.exp(q[1]/6378137))-math.pi/2),q[0]/111319.49) for q in l]
            # te grof getekend: stukken van meer dan 500 m rechtuit
            if len(p)<2 or max(math.hypot((a-c)*KY,(b-e)*KX) for (a,b),(c,e) in zip(p,p[1:]))>500:continue
            kn=lijn(p,1,('c',T,gl,0,0,int(d['document_id']),gr));ok=True
            # is dit een route naar een top? dan de plek van de top op de lijn zoeken
            w=[q for q in d['associations'].get('waypoints',[]) if q.get('waypoint_type')=='summit'];w=[q for q in w if q['document_id']==d.get('main_waypoint_id')] or sorted(w,key=lambda q:-(q.get('elevation')or 0))[:1]
            if gr and w and kn:
                x,y=json.loads(w[0]['geometry']['geom'])['coordinates'][:2];t=(math.degrees(2*math.atan(math.exp(y/6378137))-math.pi/2)*KY,x/111319.49*KX)
                a=[math.hypot(XY[k][0]-t[0],XY[k][1]-t[1]) for k in kn];j=min(range(len(a)),key=a.__getitem__)
                if a[j]<=150:
                    o={l['lang']:l for l in w[0]['locales']};TOP.append(dict(i=int(d['document_id']),gr=gr,kn=kn,j=j,top=(o.get('fr') or w[0]['locales'][0])['title'],e=w[0].get('elevation') or round(EL[kn[j]])))
        met+=ok
    X=np.array(XY);S=np.array(SOORT);ic,io=np.where(S==1)[0],np.where(S==0)[0];tc,to=cKDTree(X[ic]),cKDTree(X[io])
    brug=('b',0,0,0,0,None,None)
    for i,l in zip(ic,to.query_ball_point(X[ic],40)):
        for j in l[:3]:BU[i].append((int(io[j]),brug));BU[io[j]].append((int(i),brug))
    for i,l in zip(ic,tc.query_ball_point(X[ic],40)):
        for j in l:
            if ic[j]!=i and abs(int(ic[j])-int(i))>2:BU[i].append((int(ic[j]),brug))
    al=cKDTree(X);hut=[h for h in H.values() if inb(h['la'],h['lo'])];bij={}
    for h in hut:
        d,j=al.query((h['la']*KY,h['lo']*KX))
        if d<200:bij.setdefault(int(j),[]).append(h['i'])
    def uur(u,v,e):
        m=math.hypot(X[u][0]-X[v][0],X[u][1]-X[v][1])/4000;z=EL[v]-EL[u];w=z/300 if z>0 else -z/500
        return((m+w/2)if m>w else(w+m/2))*(1.25 if e[0]=='c' and e[1]>4 else 1)  # alpien terrein gaat langzamer
    uit=[];gezien=set()
    for s,ids in bij.items():
        if not any(kern(H[i]['la'],H[i]['lo']) for i in ids):continue
        D={s:0};V={};q=[(0,s)];doel=[]
        while q:
            t,u=heapq.heappop(q)
            if t>D[u]:continue
            if u!=s and u in bij:
                doel.append(u)
                continue  # via een hut is een losse verbinding
            for v,e in BU[u]:
                if e[6] and RANG.index(e[6])>4:continue  # AD is alleen voor topdagen
                n=t+uur(u,v,e)
                if n<9.5 and n<D.get(v,99):D[v]=n;V[v]=(u,e);heapq.heappush(q,(n,v))
        for z in doel:
            p=[z];es=[]
            while p[-1]!=s:u,e=V[p[-1]];p.append(u);es.append(e)
            p.reverse();es.reverse();ln=[math.hypot(*(X[a]-X[b])) for a,b in zip(p,p[1:])];km=sum(ln)/1000
            ck=sum(l for l,e in zip(ln,es) if e[0]=='c')/1000;kk=(min(s,z),max(s,z))
            if ck<.5 or kk in gezien:continue
            # hoogte gladstrijken, anders telt ruis mee als klimmen
            E_=np.array([EL[i] for i in p]);E_=np.convolve(np.pad(E_,3,'edge'),np.ones(7)/7,'valid');up=dn=0;r0=E_[0]
            for h in E_:
                if h-r0>10:up+=h-r0;r0=h
                elif r0-h>10:dn+=r0-h;r0=h
            T=max(e[1] for e in es);gl=max(e[2] for e in es) or int(sum(l for l,i in zip(ln,p) if ijs(X[i][0]/KY,X[i][1]/KX))>100)
            if T<5 and not gl:continue  # alleen bedoeld voor zware tochten
            # de stukken die van Camptocamp komen, om ze paars te tekenen
            stuk=[]
            for i,e in zip(range(len(es)),es):
                if e[0]!='c':continue
                c=[[round(X[q][0]/KY,5),round(X[q][1]/KX,5)] for q in p[i:i+2]]
                if stuk and i and es[i-1][0]=='c':stuk[-1].append(c[1])
                else:stuk.append(c)
            tt=sum(uur(b,a,e) for a,b,e in zip(p,p[1:],es));gezien.add(kk)
            for a in ids:
                for b in bij[z]:
                    o=oud.get((a,b));t=D[z]
                    if a==b or o and min(o['tab'],o['tba'])<=min(t,tt)*1.3:continue
                    bl={}
                    for l,e in zip(ln,es):
                        if e[5]:bl[e[5]]=bl.get(e[5],0)+l
                    bron=[i for i in sorted(bl,key=lambda i:-bl[i]) if bl[i]>200][:4];gr=[e[6] for e in es if e[6]]
                    k=max(1,len(E_)//40);uit.append(dict(a=a,b=b,km=round(km,2),up=round(up),dn=round(dn),tab=round(t,2),tba=round(tt,2),T=max(T,5) if gl else T,gl=gl,vf=max(e[3] for e in es),unk=round(sum(l*e[4] for l,e in zip(ln,es))/1000/km,2),
                        cc=bron,cl=stuk,al=max(gr,key=RANG.index) if gr else None,ck=round(ck,1),g=[[round(X[i][0]/KY,5),round(X[i][1]/KX,5)] for i in p],e=[int(x) for x in E_[::k]]+[int(E_[-1])]))
    top,weg=toppen(TOP,X,EL,BU,S,bij,H,ijs,al,KX,KY,kern,inb) if TOP else ([],[])
    json.dump(dict(uit=uit,top=top,weg=weg),open(W+f'blok/{bx}_{by}.json','w'));return f'{bx}_{by}: {len(files)} routes, {met} bruikbaar, {len(XY)} knopen, {len(uit)} verbindingen, {len(top)} topdagen'
def toppen(TOP,X,EL,BU,S,bij,H,ijs,al,KX,KY,kern,inb):
    """Topdagen: van een hut langs de route van Camptocamp naar de top, en dan de snelste weg (hooguit dezelfde graad) terug naar die hut of naar een andere."""
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import dijkstra
    N=len(X);E=np.array(EL)
    hk=[(k,[i for i in ids if (H[i].get('e') or 0)>=1300]) for k,ids in bij.items()];hk=[(k,i) for k,i in hk if i];kn=[k for k,_ in hk]
    eigen=[any(kern(H[i]['la'],H[i]['lo']) for i in ids) for _,ids in hk]
    if not any(eigen):return [],[]
    def duur(u,v,e,f):
        m=math.hypot(X[u][0]-X[v][0],X[u][1]-X[v][1])/4000;z=E[v]-E[u];w=z/300 if z>0 else -z/500
        return max(1e-5,(m+w/2 if m>w else w+m/2)*(f if e[6] else 1.25 if e[2] else 1))
    def maak(pad,f,mx_):
        es=[min((e for v,e in BU[a] if v==b and not(e[6] and RANG.index(e[6])>mx_)),key=lambda e:duur(a,b,e,f)) for a,b in zip(pad,pad[1:])];ln=[float(math.hypot(*(X[a]-X[b]))) for a,b in zip(pad,pad[1:])]
        h=E[pad];h=np.convolve(np.pad(h,3,'edge'),np.ones(7)/7,'valid') if len(h)>7 else h;up=dn=0;r=h[0]
        for q in h:
            if q-r>10:up+=q-r;r=q
            elif r-q>10:dn+=r-q;r=q
        st=[];bl={}
        for n,(a,b,e) in enumerate(zip(pad,pad[1:],es)):
            if e[5]:bl[e[5]]=bl.get(e[5],0)+ln[n]
            if e[0]!='c':continue
            c=[[round(X[q][0]/KY,5),round(X[q][1]/KX,5)] for q in(a,b)]
            if st and n and es[n-1][0]=='c':st[-1].append(c[1])
            else:st.append(c)
        km=sum(ln)/1000;k=max(1,len(h)//40);gl=int(any(e[2] for e in es) or sum(l for l,i in zip(ln,pad) if ijs(X[i][0]/KY,X[i][1]/KX))>100)
        gr=[e[6] for e in es if e[6]]
        return dict(km=round(km,2),up=round(up),dn=round(dn),tab=round(sum(duur(a,b,e,f) for a,b,e in zip(pad,pad[1:],es)),2),tba=round(sum(duur(b,a,e,f) for a,b,e in zip(pad,pad[1:],es)),2),T=max(e[1] for e in es),gl=gl,vf=max(e[3] for e in es),
            unk=round(sum(l*e[4] for l,e in zip(ln,es))/1000/km,2),cc=[i for i in sorted(bl,key=lambda i:-bl[i]) if bl[i]>200][:4],cl=st,al=max(gr,key=RANG.index) if gr else None,g=[[round(X[i][0]/KY,5),round(X[i][1]/KX,5)] for i in pad],e=[int(q) for q in h[::k]]+[int(h[-1])])
    def pad(pr,a,b):
        p=[b]
        while p[-1]!=a:
            q=int(pr[p[-1]])
            if q<0:return None
            p.append(q)
        return p[::-1]
    dagen=[];weg=[]
    for band in 'FPA':
        mx_=BAND[band];f=TRAAG[band];r_,c_,w_={},0,0;best={}
        for u in range(N):
            for v,e in BU[u]:
                if e[6] and RANG.index(e[6])>mx_:continue
                t=duur(u,v,e,f)
                if t<best.get((u,v),99):best[u,v]=t
        ij=np.array(list(best.keys()));G=csr_matrix((np.array(list(best.values())),(ij[:,0],ij[:,1])),shape=(N,N));del best
        U,PU=dijkstra(G,indices=kn,limit=9,return_predecessors=True);V,PV=dijkstra(G.T.tocsr(),indices=kn,limit=9,return_predecessors=True)  # U: hut -> punt, V: punt -> hut
        for t in TOP:
            if t['gr'][0]!=band:continue
            k=t['kn'];j=t['j'];s=k[j];klim=[]
            for zij in(k[:j+1][::-1],k[j:]):  # van de top naar beneden langs de route
                if len(zij)<6:continue
                L=np.cumsum([0]+[math.hypot(*(X[a]-X[b])) for a,b in zip(zij,zij[1:])]);eis=min(800,.5*L[-1])
                op=np.cumsum([0]+[min((duur(b,a,e,f) for v,e in BU[b] if v==a and not(e[6] and RANG.index(e[6])>mx_)),default=9) for a,b in zip(zij,zij[1:])])
                m=np.where(L>=eis)[0]
                for h in range(len(kn)):
                    if not eigen[h]:continue
                    a=U[h][[zij[q] for q in m]]+op[m];q=int(np.argmin(a))
                    if a[q]<8:klim.append((float(a[q]),h,zij[:m[q]+1]))
            gehad={}
            for a,h,z in sorted(klim,key=lambda x:x[0]):
                if h in gehad or len(gehad)>=4:continue
                gehad[h]=1;p=pad(PU[h],kn[h],z[-1])
                if not p:continue
                heen=p+z[::-1][1:]
                for h2 in [h]+[q for q in np.argsort(V[:,s])[:5] if q!=h]:
                    b=float(V[h2][s])
                    if b>7 or not 3.5<=a+b<=12:continue
                    p2=pad(PV[h2],kn[h2],s)
                    if not p2:continue
                    rond=heen+p2[::-1][1:];m_=maak(rond,f,mx_)
                    # de top moet echt op deze route liggen en boven de hut uitkomen
                    if t['e']-E[kn[h]]<300 or m_['al'] is None:continue
                    for i1 in hk[h][1]:
                        for i2 in(hk[h2][1] if h2!=h else [i1]):dagen.append(dict(m_,a=i1,b=i2,top=t['top'],te=t['e'],tp=[round(X[s][0]/KY,5),round(X[s][1]/KX,5)],gr=max(t['gr'],m_['al'],key=RANG.index),rid=t['i'],th=round(a,2)))
        if band=='P':  # wegen uit het dal naar hoge hutten, hooguit PD
            P=[p for p in json.load(open('/tmp/w/tocht/punten.json')) if inb(p['la'],p['lo'])];d,q=al.query([(p['la']*KY,p['lo']*KX) for p in P]) if P else ([],[])
            for h in range(len(kn)) if P else []:
                if not eigen[h]:continue
                o=sorted((float(V[h][q[n]]),n) for n in range(len(P)) if d[n]<150 and .7<V[h][q[n]]<8.5)[:10];z=[]
                for t,n in o:
                    if len(z)>=5 or any(math.hypot((P[n]['la']-P[m]['la'])*KY,(P[n]['lo']-P[m]['lo'])*KX)<1200 for m in z):continue
                    p=pad(PV[h],kn[h],int(q[n]))
                    if not p or len(p)<4:continue
                    z.append(n);m_=maak(p[::-1],f,mx_)
                    for i in hk[h][1]:weg.append(dict(m_,a=P[n]['i'],b=i))
        del U,V,PU,PV
    return dagen,weg
if __name__=='__main__':{'ophalen':ophalen,'routes':routes}[sys.argv[1]]()
