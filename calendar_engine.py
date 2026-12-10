from datetime import datetime, timedelta
import calendar

def muhurat(rise, setting, next_rise, weekday):
    if not all((rise,setting,next_rise)): return None
    a,b,c=map(datetime.fromisoformat,(rise,setting,next_rise))
    def span(x,y,n,i):
        return {'start':(x+(y-x)*i/n).isoformat(timespec='seconds'),'end':(x+(y-x)*(i+1)/n).isoformat(timespec='seconds')}
    order=['နေ','သောကြာ','ဗုဒ္ဓဟူး','လ','စနေ','ကြာသပတေး','အင်္ဂါ']; first=[3,6,2,5,1,4,0][weekday]
    return {'rahu':span(a,b,8,[1,6,4,5,3,2,7][weekday]),'yamaganda':span(a,b,8,[3,2,1,0,6,5,4][weekday]),'gulika':span(a,b,8,[5,4,3,2,1,0,6][weekday]),'abhijit':span(a,b,15,7),'hora':[dict(span(a,b,12,i) if i<12 else span(b,c,12,i-12),planet=order[(first+i)%7]) for i in range(24)]}

def month_days(year,month):
    return [dict(date=f'{year:04d}-{month:02d}-{d:02d}',weekday=calendar.weekday(year,month,d)) for d in range(1,calendar.monthrange(year,month)[1]+1)]
