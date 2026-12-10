import swisseph as s
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

def varga(lon,n):
 r=int(lon//30); x=lon%30; p=min(n-1,int(x*n/30))
 if n==1: return r
 if n==2: return (4 if p==0 else 3) if r%2==0 else (3 if p==0 else 4)
 if n==3: return (r+4*p)%12
 if n==9: return (9*r+p)%12
 if n==10: return (r+(8 if r%2 else 0)+p)%12
 if n==4: return (r+3*p)%12
 if n==7: return (r+6*(r%2)+p)%12
 if n==12: return (r+p)%12
 if n in (16,20,45): return (([0,4,8] if n!=20 else [0,8,4])[r%3]+p)%12
 if n==24: return ((4 if r%2==0 else 3)+p)%12
 if n==27: return (3*(r%4)+p)%12
 if n==30:
  limits=[5,10,18,25,30] if r%2==0 else [5,12,20,25,30]
  signs=[0,10,8,2,6] if r%2==0 else [1,5,11,9,7]
  return next(sign for limit,sign in zip(limits,signs) if x<limit)
 if n==40: return (6*(r%2)+p)%12
 if n==60: return (r+p)%12
 raise ValueError('Unsupported division')

def natal(date,tz,lat,lon,true=False):
 if not -89<lat<89 or not -180<=lon<=180: raise ValueError('Invalid coordinates')
 d=datetime.fromisoformat(date); z=ZoneInfo(tz); d=d.replace(tzinfo=z) if d.tzinfo is None else d.astimezone(z)
 j=d.timestamp()/86400+2440587.5
 s.set_sid_mode(s.SIDM_LAHIRI)
 flags=s.FLG_MOSEPH|s.FLG_SIDEREAL|s.FLG_SPEED
 asc=s.houses_ex(j,lat,lon,b'W',s.FLG_SIDEREAL)[1][0]
 planets=[]
 for name,k in [('နေ',s.SUN),('လ',s.MOON),('အင်္ဂါ',s.MARS),('ဗုဒ္ဓဟူး',s.MERCURY),('ကြာသပတေး',s.JUPITER),('သောကြာ',s.VENUS),('စနေ',s.SATURN),('ရာဟု',s.TRUE_NODE if true else s.MEAN_NODE)]:
  a=s.calc_ut(j,k,flags)[0]; planets.append(dict(name=name,lon=a[0],speed=a[3]))
 planets.append(dict(name='ကိတ်',lon=(planets[-1]['lon']+180)%360,speed=planets[-1]['speed']))
 for p in planets:
  x=p['lon']; p.update(nakshatra=int(x*27/360)+1,pada=int(x*108/360)%4+1)
 charts={}
 for n in (1,2,3,4,7,9,10,12,16,20,24,27,30,40,45,60):
  a=varga(asc,n); charts[n]=dict(asc=a,houses=[dict(house=h+1,sign=(a+h)%12,planets=[p['name'] for p in planets if varga(p['lon'],n)==(a+h)%12]) for h in range(12)])
 return dict(asc=asc,planets=planets,charts=charts,utc=d.astimezone(timezone.utc).isoformat())
