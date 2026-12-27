import pickle,collections,sys
d=pickle.load(open(sys.argv[1],'rb')); R=d['routes']
t={}
for r in R: t[(r['a'],r['b'])]=t[(r['b'],r['a'])]=min(r['tab'],r['tba'])
adj=collections.defaultdict(set)
for r in R: adj[r['a']].add(r['b']); adj[r['b']].add(r['a'])
keep=[r for r in R if min(r['tab'],r['tba'])<=9 and not any(max(t[(r['a'],c)],t[(c,r['b'])])<min(r['tab'],r['tba'])*0.85 for c in adj[r['a']]&adj[r['b']])]
print(len(R),len(keep),collections.Counter(r['T'] for r in keep))
pickle.dump(keep,open(sys.argv[2],'wb'))
