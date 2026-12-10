"""Preliminary local observance candidates, not a definitive ritual calendar."""
from datetime import datetime, timedelta, timezone
import swisseph as s

def candidates(start, days, zone, lat, lon):
    flags=s.FLG_MOSEPH|s.FLG_SIDEREAL
    s.set_sid_mode(s.SIDM_LAHIRI)
    def jd(d): return d.timestamp()/86400+2440587.5
    def tithi(j): return int(((s.calc_ut(j,s.MOON,flags)[0][0]-s.calc_ut(j,s.SUN,flags)[0][0])%360)/12)+1
    out=[]
    previous={}
    for i in range(-1,days):
        d=start+timedelta(days=i); a=jd(d); b=jd(d+timedelta(days=1))
        for mode, rules in [(s.CALC_RISE,{11:'Ekadashi',26:'Ekadashi',15:'Purnima',30:'Amavasya'}),(s.CALC_SET,{13:'Pradosha',28:'Pradosha'})]:
            status,t=s.rise_trans(a,s.SUN,mode,(lon,lat,0),0,15,s.FLG_MOSEPH)
            if status or not a<=t[0]<b: continue
            k=tithi(t[0]); name=rules.get(k)
            if i>=0 and name and previous.get(mode)!=k:
                out.append(dict(date=d.date().isoformat(),kind=name,tithi=k,basis='sunrise' if mode==s.CALC_RISE else 'sunset'))
            previous[mode]=k
        # Monthly Shivaratri candidate: tithi 29 at local midnight after this civil date.
        k=tithi(b)
        if i>=0 and k==29 and previous.get('midnight')!=k: out.append(dict(date=d.date().isoformat(),kind='Masik Shivaratri',tithi=k,basis='civil midnight'))
        previous['midnight']=k
        def sign(j): return int(s.calc_ut(j,s.SUN,flags)[0][0]/30)
        if i>=0 and sign(a)==8 and sign(b)==9:
            lo,hi=a,b
            for _ in range(32):
                mid=(lo+hi)/2
                if sign(mid)==8: lo=mid
                else: hi=mid
            out.append(dict(date=d.date().isoformat(),kind='Makar Sankranti',basis='sidereal ingress',time=datetime.fromtimestamp(((lo+hi)/2-2440587.5)*86400,timezone.utc).astimezone(zone).isoformat(timespec='seconds')))
    return out

def annual_candidates(start, days, zone, lat, lon):
    """Approximate Amanta month by sidereal solar sign at preceding new moon.
    Intercalary months and ritual exceptions are not resolved; candidates only.
    """
    flags=s.FLG_MOSEPH|s.FLG_SIDEREAL
    s.set_sid_mode(s.SIDM_LAHIRI)
    def jd(d): return d.timestamp()/86400+2440587.5
    def phase(j): return (s.calc_ut(j,s.MOON,flags)[0][0]-s.calc_ut(j,s.SUN,flags)[0][0])%360
    def month(j):
        hi=j; lo=j-1
        while phase(lo)<=phase(hi):
            hi=lo; lo-=1
            if j-lo>35: raise ValueError("New moon not bracketed")
        for _ in range(35):
            mid=(lo+hi)/2
            if phase(mid)>180: lo=mid
            else: hi=mid
        return int(s.calc_ut((lo+hi)/2,s.SUN,flags)[0][0]/30)
    # Amanta Chaitra begins near Pisces new moon (sign 11).
    rules=[(11,9,'Rama Navami','sunrise'),(11,15,'Hanuman Jayanti','sunrise'),(2,15,'Guru Purnima','sunrise'),(4,4,'Ganesh Chaturthi','midday'),(3,23,'Krishna Janmashtami','midnight'),(5,1,'Sharad Navaratri','sunrise'),(5,30,'Diwali','sunset'),(9,29,'Maha Shivaratri','midnight'),(10,15,'Holi / Holika Dahan','sunset')]
    out=[]; seen=set()
    for i in range(-1,days):
        d=start+timedelta(days=i); a=jd(d); b=jd(d+timedelta(days=1)); times={'midnight':b}
        for mode,key in [(s.CALC_RISE,'sunrise'),(s.CALC_SET,'sunset')]:
            status,t=s.rise_trans(a,s.SUN,mode,(lon,lat,0),0,15,s.FLG_MOSEPH)
            if not status and a<=t[0]<b: times[key]=t[0]
        if 'sunrise' in times and 'sunset' in times: times['midday']=(times['sunrise']+times['sunset'])/2
        for m,k,name,basis in rules:
            if basis not in times: continue
            j=times[basis]
            if name=='Holi / Holika Dahan':
                # Candidate when full-moon tithi overlaps the evening window.
                if not any(int(phase(j+h/24)/12)+1==k and month(j+h/24)==m for h in range(5)): continue
            elif int(phase(j)/12)+1!=k or month(j)!=m: continue
            if any(n==name and abs(i-p)<=2 for n,p in seen): continue
            seen.add((name,i))
            if i>=0: out.append(dict(date=d.date().isoformat(),kind=name,tithi=k,basis=basis,preliminary=True))
    # Rangwali Holi candidate follows the local Holika Dahan civil date.
    for name,i in sorted(seen,key=lambda x:x[1]):
        if name=='Holi / Holika Dahan' and 0<=i+1<days:
            out.append(dict(date=(start+timedelta(days=i+1)).date().isoformat(),kind='Rangwali Holi',basis='day after Holika Dahan candidate',preliminary=True))
    out.sort(key=lambda x:x['date'])
    return out
