from flask import Flask, request, jsonify, send_from_directory
import swisseph as s
from datetime import datetime, timezone, timedelta
from calendar_engine import muhurat, month_days
from zoneinfo import ZoneInfo
from threading import Lock
from pathlib import Path
app=Flask(__name__); lock=Lock()
@app.get('/')
def home(): return send_from_directory(Path(__file__).parent,'index.html')
@app.get('/manifest.webmanifest')
@app.get('/sw.js')
@app.get('/icon-192.png')
@app.get('/icon-512.png')
def pwa_asset():
 return send_from_directory(Path(__file__).parent,request.path.lstrip('/'))
@app.get('/api/panchang')
def calc():
 try:
  z=ZoneInfo(request.args.get('tz','Asia/Yangon')); d=datetime.fromisoformat(request.args['date']); d=d.replace(tzinfo=z) if d.tzinfo is None else d.astimezone(z); u=d.astimezone(timezone.utc)
  def jd(u): return s.julday(u.year,u.month,u.day,u.hour+u.minute/60+(u.second+u.microsecond/1e6)/3600)
  def fmt(j): return datetime.fromtimestamp((j-2440587.5)*86400,timezone.utc).astimezone(z).isoformat(timespec='seconds')
  j=jd(u); lat=float(request.args.get('lat',21.9588)); lon=float(request.args.get('lon',96.0891))
  if not -90<=lat<=90 or not -180<=lon<=180: raise ValueError('Invalid coordinates')
  with lock:
   s.set_sid_mode(s.SIDM_LAHIRI)
   def pos(t,k): return s.calc_ut(t,k,s.FLG_MOSEPH|s.FLG_SIDEREAL|s.FLG_SPEED)[0]
   p=[]
   for name,k in [('နေ',s.SUN),('လ',s.MOON),('အင်္ဂါ',s.MARS),('ဗုဒ္ဓဟူး',s.MERCURY),('ကြာသပတေး',s.JUPITER),('သောကြာ',s.VENUS),('စနေ',s.SATURN),('ရာဟု',s.TRUE_NODE if request.args.get('node')=='true' else s.MEAN_NODE)]:
    a=pos(j,k); p.append(dict(name=name,lon=a[0],speed=a[3]))
   p.append(dict(name='ကိတ်',lon=(p[-1]['lon']+180)%360,speed=p[-1]['speed'])); ay=s.get_ayanamsa_ut(j)
   def phase(t,kind):
    m=pos(t,s.MOON)[0]; a=pos(t,s.SUN)[0]
    return {'tithi':(m-a)%360,'nakshatra':m,'yoga':(m+a)%360,'karana':(m-a)%360}[kind]
   def interval(kind,n):
    def idx(t): return int(phase(t,kind)*n/360)
    k=idx(j); ends=[]
    for direction in [-1,1]:
     a=j; b=j
     for _ in range(120):
      b+=direction/24
      if idx(b)!=k: break
      a=b
     else: raise ValueError('Boundary not found')
     for _ in range(30):
      c=(a+b)/2
      if idx(c)==k: a=c
      else: b=c
     ends.append(fmt((a+b)/2))
    return dict(start=ends[0],end=ends[1])
   intervals={k:interval(k,n) for k,n in [('tithi',30),('nakshatra',27),('yoga',27),('karana',60)]}
   midnight=jd(d.replace(hour=0,minute=0,second=0,microsecond=0).astimezone(timezone.utc)); events={}
   for name,body,mode in [('sunrise',s.SUN,s.CALC_RISE),('sunset',s.SUN,s.CALC_SET),('moonrise',s.MOON,s.CALC_RISE),('moonset',s.MOON,s.CALC_SET)]:
    status,t=s.rise_trans(midnight,body,mode,(lon,lat,0),0,15,s.FLG_MOSEPH)
    events[name]=fmt(t[0]) if status==0 and datetime.fromisoformat(fmt(t[0])).date()==d.date() else None
   tomorrow=d.replace(hour=0,minute=0,second=0,microsecond=0)+timedelta(days=1)
   status,t=s.rise_trans(jd(tomorrow.astimezone(timezone.utc)),s.SUN,s.CALC_RISE,(lon,lat,0),0,15,s.FLG_MOSEPH)
   next_rise=fmt(t[0]) if status==0 and datetime.fromisoformat(fmt(t[0])).date()==tomorrow.date() else None
  from timing import extra, durmuhurta, nakshatra_windows, gowri_slots
  additional=extra(events['sunrise'],events['sunset'],next_rise,d.weekday())
  if additional is not None: additional['durmuhurta']=durmuhurta(events['sunrise'],events['sunset'],next_rise,d.weekday())
  if additional is not None: additional["gowri_slots"]=gowri_slots(events["sunrise"],events["sunset"],next_rise)
  periods=muhurat(events['sunrise'],events['sunset'],next_rise,d.weekday())
  m=p[1]['lon']; sun=p[0]['lon']; e=(m-sun)%360; k=int(e/6)
  return jsonify(nakshatra_windows=nakshatra_windows(int(m*27/360)+1,**intervals["nakshatra"]),additional=additional,muhurat=periods,planets=p,ayanamsa=ay,tithi=int(e/12)+1,nakshatra=int(m*27/360)+1,pada=int(m*108/360)%4+1,yoga=int(((m+sun)%360)*27/360)+1,karana=([10]+[i%7 for i in range(56)]+[7,8,9])[k],utc=u.isoformat(),intervals=intervals,events=events,weekday=d.weekday())
 except Exception as e: return jsonify(error=str(e)),400
@app.get('/api/calendar')
def calendar_view():
 try:
  year=int(request.args['year']); month=int(request.args.get('month',1)); z=ZoneInfo(request.args.get('tz','Asia/Yangon')); lat=float(request.args.get('lat',21.9588)); lon=float(request.args.get('lon',96.0891))
  if not 1<=year<=9998 or not -90<=lat<=90 or not -180<=lon<=180: raise ValueError('Invalid input')
  days=month_days(year,month)
  with lock:
   s.set_sid_mode(s.SIDM_LAHIRI)
   for day in days:
    u=datetime.fromisoformat(day['date']).replace(tzinfo=z).astimezone(timezone.utc); j=s.julday(u.year,u.month,u.day,u.hour+u.minute/60+u.second/3600)
    status,t=s.rise_trans(j,s.SUN,s.CALC_RISE,(lon,lat,0),0,15,s.FLG_MOSEPH)
    if status!=0 or datetime.fromtimestamp((t[0]-2440587.5)*86400,timezone.utc).astimezone(z).date().isoformat()!=day['date']: continue
    a=s.calc_ut(t[0],s.SUN,s.FLG_MOSEPH|s.FLG_SIDEREAL)[0][0]; m=s.calc_ut(t[0],s.MOON,s.FLG_MOSEPH|s.FLG_SIDEREAL)[0][0]; day.update(tithi=int((m-a)%360/12)+1,nakshatra=int(m*27/360)+1)
  return jsonify(days=days)
 except Exception as e: return jsonify(error=str(e)),400
@app.get('/api/transits')
def transits():
 try:
  from transit import scan
  z=ZoneInfo(request.args.get('tz','Asia/Yangon')); d=datetime.fromisoformat(request.args['date']); d=d.replace(tzinfo=z) if d.tzinfo is None else d.astimezone(z)
  days=int(request.args.get('days',30))
  if not 1<=days<=366: raise ValueError('Choose 1–366 days')
  j=d.timestamp()/86400+2440587.5
  with lock: events=scan(j,days,request.args.get('node')=='true')
  for e in events: e['time']=datetime.fromtimestamp((e.pop('jd')-2440587.5)*86400,timezone.utc).astimezone(z).isoformat(timespec='seconds')
  return jsonify(events=events)
 except Exception as e: return jsonify(error=str(e)),400
@app.get('/api/natal')
def natal_view():
 try:
  from natal import natal
  with lock: result=natal(request.args['date'],request.args.get('tz','Asia/Yangon'),float(request.args.get('lat',21.9588)),float(request.args.get('lon',96.0891)),request.args.get('node')=='true')
  return jsonify(result)
 except Exception as e: return jsonify(error=str(e)),400
@app.get('/api/dasha')
def dasha_view():
 try:
  from natal import natal
  from dasha import calculate
  z=ZoneInfo(request.args.get('tz','Asia/Yangon'))
  def parse(v):
   d=datetime.fromisoformat(v); return d.replace(tzinfo=z) if d.tzinfo is None else d.astimezone(z)
  b=parse(request.args['date']); at=parse(request.args['at']) if request.args.get('at') else datetime.now(z)
  with lock: result=natal(request.args['date'],z.key,float(request.args.get('lat',21.9588)),float(request.args.get('lon',96.0891)))
  return jsonify(periods=calculate(result['planets'][1]['lon'],b.astimezone(timezone.utc),at.astimezone(timezone.utc)),year_days=365.25)
 except Exception as e: return jsonify(error=str(e)),400
@app.post('/api/matching')
def matching_view():
 try:
  from matching import compare
  data=request.get_json()
  with lock: result=compare(data['a'],data['b'],data.get('node')=='true')
  return jsonify(result)
 except Exception as e: return jsonify(error=str(e)),400
@app.get('/api/astronomy')
def astronomy_view():
 try:
  from astronomy import events, observances, local_eclipses
  z=ZoneInfo(request.args.get('tz','Asia/Yangon')); d=datetime.fromisoformat(request.args['date']); d=d.replace(tzinfo=z) if d.tzinfo is None else d.astimezone(z); d=d.replace(hour=0,minute=0,second=0,microsecond=0)
  days=int(request.args.get('days',30)); lat=float(request.args.get('lat',21.9588)); lon=float(request.args.get('lon',96.0891))
  if not 1<=days<=366 or not -90<=lat<=90 or not -180<=lon<=180: raise ValueError('Invalid input')
  j=d.timestamp()/86400+2440587.5
  with lock: rows=sorted(events(j,days,lat,lon)+observances(j,days,lat,lon)+local_eclipses(j,days,lat,lon),key=lambda e:e['jd'])
  for e in rows: e['time']=datetime.fromtimestamp((e.pop('jd')-2440587.5)*86400,timezone.utc).astimezone(z).isoformat(timespec='seconds')
  for e in rows:
   if 'contacts' in e: e['contacts']={k:datetime.fromtimestamp((v-2440587.5)*86400,timezone.utc).astimezone(z).isoformat(timespec='seconds') for k,v in e['contacts'].items()}
  return jsonify(events=rows)
 except Exception as e: return jsonify(error=str(e)),400
@app.get('/api/festivals')
def festival_view():
 try:
  from festivals import candidates, annual_candidates
  z=ZoneInfo(request.args.get('tz','Asia/Yangon')); d=datetime.fromisoformat(request.args['date']); d=d.replace(tzinfo=z) if d.tzinfo is None else d.astimezone(z); d=d.replace(hour=0,minute=0,second=0,microsecond=0)
  days=int(request.args.get('days',366)); lat=float(request.args.get('lat',21.9588)); lon=float(request.args.get('lon',96.0891))
  if not 1<=days<=366 or not -90<=lat<=90 or not -180<=lon<=180: raise ValueError('Invalid input')
  with lock: rows=sorted(candidates(d,days,z,lat,lon)+annual_candidates(d,days,z,lat,lon),key=lambda x:x["date"])
  return jsonify(events=rows, preliminary=True)
 except Exception as e: return jsonify(error=str(e)),400
@app.get('/api/myanmar-calendar')
def myanmar_calendar_view():
 try:
  from myanmar_calendar import convert, traditional_days
  from datetime import date
  year=int(request.args['year']); month=int(request.args['month'])
  if not 1951<=year<=2100: raise ValueError('Supported years: 1951–2100')
  rows=month_days(year,month)
  for row in rows:
   d=date.fromisoformat(row['date']); row.update(convert(d)); row.update(traditional_days(d,row['month'],row['day']))
  return jsonify(days=rows, preliminary=True)
 except Exception as e: return jsonify(error=str(e)),400
@app.get('/api/myanmar-convert')
def myanmar_convert_view():
 try:
  from myanmar_calendar import convert, reverse
  from datetime import date
  if request.args.get('date'):
   d=date.fromisoformat(request.args['date'])
  else:
   d=reverse(int(request.args['year']),int(request.args['month']),int(request.args['day']))
  if not 1951<=d.year<=2100: raise ValueError('Supported years: 1951–2100')
  return jsonify(date=d.isoformat(),myanmar=convert(d),preliminary=True)
 except Exception as e: return jsonify(error=str(e)),400
@app.get('/api/timezones')
def timezones_view():
 from zoneinfo import available_timezones
 return jsonify(zones=sorted(available_timezones()))
if __name__=='__main__': app.run(host='0.0.0.0',port=8000)
