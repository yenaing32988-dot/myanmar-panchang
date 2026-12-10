from natal import natal

# Natural planetary friendship (Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn).
LORDS=(2,5,3,1,0,3,5,2,4,6,6,4)
FRIENDS=({1,2,4},{0,3},{0,1,4},{0,5},{0,1,2},{3,6},{3,5})
ENEMIES=({5,6},set(),{3},{1},{3,5},{0,1},{0,1,2})
def maitri(r1,r2):
 a,b=LORDS[r1],LORDS[r2]
 if a==b: return 5
 def relation(x,y):
  return 1 if y in FRIENDS[x] else -1 if y in ENEMIES[x] else 0
 pair=tuple(sorted((relation(a,b),relation(b,a))))
 return {(-1,-1):0,(-1,0):0.5,(-1,1):1,(0,0):3,(0,1):4,(1,1):5}[pair]

def compare(a,b,true=False):
 charts=[natal(x['date'],x['tz'],float(x['lat']),float(x['lon']),true) for x in (a,b)]
 moons=[c['planets'][1] for c in charts]
 n=[p['nakshatra']-1 for p in moons]; r=[int(p['lon']//30) for p in moons]
 # Varna: first chart is groom, second is bride (traditional convention).
 varna_rank=[2,1,0,3,2,1,0,3,2,1,0,3]
 varna=int(varna_rank[r[0]]>=varna_rank[r[1]])
 # Tara: inclusive count in each direction; residues 3,5,7 unfavorable.
 counts=[(n[1]-n[0])%27+1,(n[0]-n[1])%27+1]
 tara=sum(1.5 for k in counts if k%9 not in (3,5,7))
 # Nadi groups follow repeating Aadi/Madhya/Antya/Antya/Madhya/Aadi pattern.
 groups=[0,1,2,2,1,0,0,1,2,2,1,0,0,1,2,2,1,0,0,1,2,2,1,0,0,1,2]
 nadi=8 if groups[n[0]]!=groups[n[1]] else 0
 distance=(r[1]-r[0])%12+1
 bhakoot=0 if distance in (2,12,5,9,6,8) else 7
 graha=maitri(*r)
 mars=[]
 for c in charts:
  sign=int(c['planets'][2]['lon']//30)
  refs={'ascendant':c['asc'],'moon':c['planets'][1]['lon'],'venus':c['planets'][5]['lon']}
  checks={}
  for name,lon in refs.items():
   house=(sign-int(lon//30))%12+1
   checks[name]={'house':house,'flag':house in (1,2,4,7,8,12)}
  mars.append(dict(checks['ascendant'],references=checks))
 return dict(charts=charts,scores=[{'name':'Varna','score':varna,'max':1},{'name':'Graha Maitri','score':graha,'max':5},{'name':'Tara','score':tara,'max':3},{'name':'Nadi','score':nadi,'max':8},{'name':'Bhakoot','score':bhakoot,'max':7}],partial_total=varna+tara+nadi+bhakoot+graha,partial_max=24,mars=mars)
