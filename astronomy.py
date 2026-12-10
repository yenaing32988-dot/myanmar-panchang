import swisseph as s
from datetime import datetime, timezone

def events(start, days, lat, lon):
 end=start+days; out=[]; flags=s.FLG_MOSEPH
 def add(j,kind,**extra):
  if start<=j<end: out.append(dict(jd=j,kind=kind,**extra))
 def angle(j): return (s.calc_ut(j,s.MOON,flags)[0][0]-s.calc_ut(j,s.SUN,flags)[0][0])%360
 a=start; x=angle(a)
 while a<end:
  b=min(a+0.25,end); y=angle(b); delta=(y-x)%360
  for target,name in [(0,'new'),(90,'first'),(180,'full'),(270,'last')]:
   if 0<(target-x)%360<=delta:
    lo,hi=a,b
    for _ in range(32):
     mid=(lo+hi)/2
     if (angle(mid)-x)%360<(target-x)%360: lo=mid
     else: hi=mid
    add((lo+hi)/2,name)
  a,x=b,y
 for kind,fn in [('solar',s.sol_eclipse_when_glob),('lunar',s.lun_eclipse_when)]:
  j=start-0.01
  while True:
   typ,t=fn(j,flags,0,False); peak=t[0]
   if peak>=end: break
   label=next((name for bit,name in [(s.ECL_TOTAL,'total'),(s.ECL_ANNULAR_TOTAL,'hybrid'),(s.ECL_ANNULAR,'annular'),(s.ECL_PARTIAL,'partial'),(s.ECL_PENUMBRAL,'penumbral')] if typ&bit),'unknown')
   add(peak,kind,type=label); j=peak+1
 return sorted(out,key=lambda e:e['jd'])

def observances(start,days,lat,lon):
 out=[]; s.set_sid_mode(s.SIDM_LAHIRI); flags=s.FLG_MOSEPH|s.FLG_SIDEREAL
 for i in range(days):
  j=start+i; status,t=s.rise_trans(j,s.SUN,s.CALC_RISE,(lon,lat,0),0,15,s.FLG_MOSEPH)
  if status or t[0]>=j+1: continue
  a=s.calc_ut(t[0],s.SUN,flags)[0][0]; m=s.calc_ut(t[0],s.MOON,flags)[0][0]; k=int((m-a)%360/12)+1
  if k in (8,15,23,30): out.append(dict(jd=t[0],kind='uposatha_candidate',tithi=k))
 return out

def local_eclipses(start, days, lat, lon):
 out=[]
 for kind,fn,indices in [('solar_local',s.sol_eclipse_when_loc,{'first':1,'last':4,'sunrise':5,'sunset':6}),('lunar_local',s.lun_eclipse_when_loc,{'partial_start':2,'partial_end':3,'total_start':4,'total_end':5,'penumbral_start':6,'penumbral_end':7,'moonrise':8,'moonset':9})]:
  j=start-0.01
  while True:
   typ,t,attr=fn(j,(lon,lat,0),s.FLG_MOSEPH,False)
   if t[0]>=start+days: break
   if t[0]>=start:
    label=next((name for bit,name in [(s.ECL_TOTAL,'total'),(s.ECL_ANNULAR,'annular'),(s.ECL_PARTIAL,'partial'),(s.ECL_PENUMBRAL,'penumbral')] if typ&bit),'unknown')
    out.append(dict(jd=t[0],kind=kind,type=label,contacts={k:t[i] for k,i in indices.items() if t[i]>0}))
   j=t[0]+1
 return out
