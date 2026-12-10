"""Myanmar civil calendar, modern era (ME >= 1312). Mean solar/lunar constants."""
from datetime import date
from math import floor
SY=1577917828/4320000
LM=1577917828/53433336
MO=1954168.050623
EX={1377:1}
def rnd(x): return floor(x+0.5)
def watat(y):
    ed=(SY*(y+3739))%LM
    if ed<(SY/12-LM)*4: ed+=LM
    fm=rnd(SY*y+MO-ed+4.5*LM-0.5+EX.get(y,0))
    w=int(ed>=LM-(SY/12-LM)*8)
    if y in (1344,1345): w=1-w
    return w,fm
def convert(d):
    j=d.toordinal()+1721425
    y=floor((j-0.5-MO)/SY)
    if y<1312: raise ValueError('Modern Myanmar calendar only (ME 1312 onward)')
    w,fm=watat(y)
    for k in range(1,4):
        prev,pfm=watat(y-k)
        if prev: break
    else: raise ValueError('Watat year not found')
    typ=0 if not w else floor(((fm-pfm)%354)/31)+1
    if w and (fm-pfm)%354 not in (30,31): raise ValueError('Invalid watat interval')
    tg=pfm+354*k-102
    dd=j-tg+1; b=typ//2; c=1//(typ+1); yl=354+(1-c)*30+b
    mt=(dd-1)//yl; dd-=mt*yl
    a=(dd+423)//512
    m=floor((dd-b*a+c*a*30+29.26)/29.544)
    e=(m+12)//16; f=(m+11)//16
    md=dd-floor(29.544*m-29.26)-b*e+c*f*30
    m+=f*3-e*4+12*mt
    ml=30-m%2+(b if m==3 else 0)
    names=['ပထမဝါဆို','တန်ခူး','ကဆုန်','နယုန်','ဝါဆို','ဝါခေါင်','တော်သလင်း','သီတင်းကျွတ်','တန်ဆောင်မုန်း','နတ်တော်','ပြာသို','တပို့တွဲ','တပေါင်း','နှောင်းတန်ခူး','နှောင်းကဆုန်']
    if not 0<=m<len(names) or not 1<=md<=ml: raise ValueError('Calendar boundary outside supported range')
    phase='လပြည့်' if md==15 else 'လကွယ်' if md==ml else 'လဆန်း' if md<15 else 'လဆုတ်'
    return dict(year=y,month=m,month_name=names[m],day=md,phase=phase,fortnight_day=md if md<=15 else md-15,sabbath=md in (8,15,23,ml),year_type=typ)

def traditional_days(d, m, md):
    """Civil calendar astrology rules; weekday Saturday=0. Late months normalized."""
    wd=(d.weekday()+2)%7
    m=m%12 if m>12 else m
    m=m or 4
    q=m%4
    mf=(md-1)%15+1
    yatyaza=wd in (q//2+4, ((1-q//2)+q%2)*(1+2*(q%2)))
    pyathada=q==[1,3,3,0,2,1,2][wd]
    afternoon=q==0 and wd==4
    return {'yatyaza':yatyaza,'pyathada':pyathada,'afternoon_pyathada':afternoon,
            'thamanyo':(wd-((m-1-(m//9)) * 2-(m-1-(m//9))//8)%7)%7<=1,
            'thamaphyu':mf in ([1,2,6,6,5,6,7][wd],[0,1,0,0,0,3,3][wd]) or (mf==4 and wd==5),
            'yatpote':mf==[8,1,4,6,9,8,7][wd],
            'nagapor':md==[26,21,2,10,18,2,21][wd] or md==[17,19,1,0,9,0,0][wd] or (md==2 and wd==1) or (wd==2 and md in (12,4,18)),
            'mahayatkyan':mf==(((m%12)+1)//2+4)%6+1,
            'dragon_direction':['အနောက်','မြောက်','အရှေ့','တောင်'][(m%12)//3]}

def reverse(year, month, day):
    """Find exact civil date within the supported Gregorian interval."""
    from datetime import timedelta
    if not 1312 <= year <= 1462 or not 0 <= month <= 14 or not 1 <= day <= 30:
        raise ValueError('Invalid Myanmar date or unsupported year')
    start=max(date(1951,1,1),date(year+638,1,1)); end=min(date(2100,12,31),date(year+639,12,31))
    while start<=end:
        r=convert(start)
        if (r['year'],r['month'],r['day'])==(year,month,day): return start
        start+=timedelta(days=1)
    raise ValueError('Myanmar date does not exist in supported range')
