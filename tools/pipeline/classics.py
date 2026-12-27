import json,math
H={h['i']:h for h in json.load(open('/tmp/w/site2/huts.json'))}
R=json.load(open('/tmp/w/site2/routes.json'))
P=set()
for r in R: P.add((r['a'],r['b']));P.add((r['b'],r['a']))
T=[
('Stubaier Höhenweg','Klassieke rondtocht door de Stubaier Alpen. Veel klimmen en dalen, enkele beveiligde stukken.',['w84674198','w84547654','w168890140','w103209591','w117966153','w172609525','w477497580','w27028455']),
('Berliner Höhenweg','Zillertal: hooggelegen panoramapad langs de gletsjers van de Zillertaler Alpen.',['w39727697','w178754385','w39911021','w149548194','n7884886401','w124262161','w59484532','w141323531']),
('Venediger Höhenweg','Oost-Tirol: langs de zuidkant van de Großvenediger.',['w140263351','w192253929','w152613126','w153767024']),
('Lechtaler Höhenweg','Tirol: lange, ruige hoogteroute door de Lechtaler Alpen.',['w132681267','w194341853','w37977668','w163539999','w297173189']),
('Ötztaler Höhenweg','Ötztal: van de Breslauer Hütte onder de Wildspitze naar de Similaunhütte op de grens met Zuid-Tirol.',['w86299919','w183971836','w122902604','w84977315','w84977320']),
('Rondom de Grossglockner','Hohe Tauern: van hut naar hut rond de hoogste berg van Oostenrijk.',['w78167535','w126348573','w126087678','w724669146','w114133557']),
('Alta Via 1','Dolomieten: de beroemdste huttentocht van de Dolomieten, van Braies naar het zuiden.',['w121491779','w103325526','w237733853','w200336118','w200226208','w200217396','w200218638','w183195927','w183203075','w183315385','w111825720']),
('Haute Route, wandelvariant','Wallis: het hutten-deel van de Walker\'s Haute Route, met de Lac des Dix en de ladders van de Pas de Chèvre.',['n309759750','w208112909','w208112912','w208112911']),
]
out=[]
for name,desc,ids in T:
    it=[];miss=[]
    for k,i in enumerate(ids):
        assert i in H,(name,i)
        if k==0: it.append(i); continue
        a=ids[k-1]
        if (a,i) in P: it.append(i)
        else:
            d=math.hypot((H[a]['la']-H[i]['la'])*111,(H[a]['lo']-H[i]['lo'])*111*math.cos(math.radians(H[i]['la'])))
            miss.append((H[a]['n'],H[i]['n'],round(d,1))); it.append('~'+i)
    out.append(dict(n=name,d=desc,t='|'.join(it)))
    print(name,len(ids),'free legs',miss)
json.dump(out,open('/tmp/w/site2/classics.json','w'),ensure_ascii=False)
