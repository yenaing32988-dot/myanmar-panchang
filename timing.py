from datetime import datetime, timedelta, timezone

def extra(rise, setting, next_rise, weekday):
 if not all((rise,setting,next_rise)): return None
 a,b,c=[datetime.fromisoformat(x) for x in (rise,setting,next_rise)]
 z=a.tzinfo
 a,b,c=[x.astimezone(timezone.utc) for x in (a,b,c)]
 def span(x,y,n,i):
  return {k:v.astimezone(z).isoformat(timespec='seconds') for k,v in [('start',x+(y-x)*i/n),('end',x+(y-x)*(i+1)/n)]}
 names=['Udveg','Char','Labh','Amrit','Kaal','Shubh','Rog']
 day=[3,6,2,5,1,4,0][weekday]
 # Sunday Udveg, Monday Amrit, Tuesday Rog, Wednesday Labh, Thursday Shubh, Friday Char, Saturday Kaal
 night=[1,4,0,3,6,2,5][weekday]
 night_names=['Shubh','Amrit','Char','Rog','Kaal','Labh','Udveg']
 night=[2,4,6,1,3,5,0][weekday]
 # Day and night each divided into fifteen proportional muhurtas.
 segments=[dict(span(x,y,15,i),period=period,index=i+1) for x,y,period in [(a,b,'day'),(b,c,'night')] for i in range(15)]
 return {'muhurta_segments':segments,'choghadiya':[dict(span(x,y,8,i),name=(names if p=='day' else night_names)[(start+i)%7],period=p) for x,y,start,p in [(a,b,day,'day'),(b,c,night,'night')] for i in range(8)], 'brahma':{'start':(a-timedelta(minutes=96)).astimezone(z).isoformat(timespec='seconds'),'end':(a-timedelta(minutes=48)).astimezone(z).isoformat(timespec='seconds')}}

def durmuhurta(rise, setting, next_rise, weekday):
 if not all((rise,setting,next_rise)): return []
 a,b,c=map(datetime.fromisoformat,(rise,setting,next_rise)); z=a.tzinfo
 a,b,c=[x.astimezone(timezone.utc) for x in (a,b,c)]
 # Monday through Sunday; zero-based proportional muhurta slots.
 slots=[ [('day',8),('day',11)], [('day',3),('night',6)], [('day',7)], [('day',5),('day',11)], [('day',3),('day',8)], [('day',0),('day',1)], [('day',13)] ][weekday]
 result=[]
 for period,i in slots:
  x,y=(a,b) if period=='day' else (b,c)
  result.append(dict(period=period,start=(x+(y-x)*i/15).astimezone(z).isoformat(timespec='seconds'),end=(x+(y-x)*(i+1)/15).astimezone(z).isoformat(timespec='seconds')))
 return result

def nakshatra_windows(index, start, end):
 """Draft traditional Varjyam offsets in ghatis."""
 offsets=[50,24,30,40,14,21,30,20,32,30,20,18,21,20,14,14,10,14,20,24,20,10,10,18,16,24,30]
 if not 1<=index<=27: raise ValueError('Invalid nakshatra')
 a,b=map(datetime.fromisoformat,(start,end)); z=a.tzinfo
 a,b=[x.astimezone(timezone.utc) for x in (a,b)]
 if b<=a: raise ValueError('Invalid interval')
 def window(offset):
  return dict(start=(a+(b-a)*offset/60).astimezone(z).isoformat(timespec='seconds'),end=(a+(b-a)*(offset+4)/60).astimezone(z).isoformat(timespec='seconds'))
 # Mula has two traditional Varjyam windows.
 amrit=[42,48,54,52,38,35,54,44,56,54,44,42,45,44,38,38,34,38,44,48,44,34,34,42,40,48,54]
 return {'amrit_kalam':[window(amrit[index-1])], 'amrit_method':'unverified_traditional_offsets', 'varjyam':[window(x) for x in ([20,56] if index==19 else [offsets[index-1]])], 'method':'proportional_ghati_draft'}

def gowri_slots(rise, setting, next_rise):
 """Eight proportional day/night slots; traditional labels not yet verified."""
 if not all((rise,setting,next_rise)): return []
 a,b,c=map(datetime.fromisoformat,(rise,setting,next_rise)); z=a.tzinfo
 a,b,c=[x.astimezone(timezone.utc) for x in (a,b,c)]
 if not a<b<c: return []
 return [dict(period=p,index=i+1,start=(x+(y-x)*i/8).astimezone(z).isoformat(timespec='seconds'),end=(x+(y-x)*(i+1)/8).astimezone(z).isoformat(timespec='seconds')) for p,x,y in [('day',a,b),('night',b,c)] for i in range(8)]
