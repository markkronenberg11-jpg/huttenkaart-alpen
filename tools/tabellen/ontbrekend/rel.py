import osmium,sys
for o in osmium.FileProcessor(sys.argv[1],osmium.osm.RELATION).with_filter(osmium.filter.KeyFilter('tourism','disused:tourism')):
    t=dict(o.tags)
    if t.get('tourism') in('alpine_hut','wilderness_hut') or 'hut' in t.get('disused:tourism',''):print('r%d'%o.id,t.get('name'),t.get('tourism'),t.get('ele'),t.get('website'))
