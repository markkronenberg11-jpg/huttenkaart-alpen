import osmium,sys,json
TO={'hotel','guest_house','hostel','chalet','motel','camp_site','apartment','alpine_hut','wilderness_hut'};AM={'restaurant','cafe','pub','bar','fast_food','biergarten','shelter'}
o=[]
fp=osmium.FileProcessor(sys.argv[1]).with_locations().with_filter(osmium.filter.KeyFilter('tourism','amenity')) if False else None
class H(osmium.SimpleHandler):
    def t(s,x,k,la,lo):
        t=dict(x.tags)
        if t.get('name') and (t.get('tourism') in TO or t.get('amenity') in AM):o.append(dict(i=k+str(x.id),la=la,lo=lo,t=t))
    def node(s,n):
        if len(n.tags) and 'name' in n.tags:s.t(n,'n',n.location.lat,n.location.lon)
    def way(s,w):
        if 'name' in w.tags and ('tourism' in w.tags or 'amenity' in w.tags):
            c=[(p.lat,p.lon) for p in w.nodes if p.location.valid()]
            if c:s.t(w,'w',sum(a for a,_ in c)/len(c),sum(b for _,b in c)/len(c))
H().apply_file(sys.argv[1],locations=True,idx='flex_mem')
json.dump(o,open(sys.argv[2],'w'),ensure_ascii=False);print(sys.argv[1],len(o))
