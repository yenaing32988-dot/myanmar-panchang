import swisseph as s
from itertools import combinations

def scan(start, days, true_node=False):
    s.set_sid_mode(s.SIDM_LAHIRI)
    bodies=[('နေ',s.SUN),('လ',s.MOON),('အင်္ဂါ',s.MARS),('ဗုဒ္ဓဟူး',s.MERCURY),('ကြာသပတေး',s.JUPITER),('သောကြာ',s.VENUS),('စနေ',s.SATURN),('ရာဟု',s.TRUE_NODE if true_node else s.MEAN_NODE),('ကိတ်',None)]
    def pos(t,i):
        a=s.calc_ut(t,bodies[i][1] if i!=8 else bodies[7][1],s.FLG_MOSEPH|s.FLG_SIDEREAL|s.FLG_SPEED)[0]
        return ((a[0]+(180 if i==8 else 0))%360,a[3])
    def wrap(x): return (x+180)%360-180
    def root(a,b,f):
        v=f(a)
        for _ in range(25):
            c=(a+b)/2
            if (f(c)>=0)==(v>=0): a=c
            else: b=c
        return (a+b)/2
    out=[]
    limits={2:(17,17),3:(14,12),4:(11,11),5:(10,8),6:(15,15)}
    def combustion(t,i):
        lon,speed=pos(t,i)
        return abs(wrap(lon-pos(t,0)[0]))-limits[i][int(speed<0)]
    def add(t,kind,i,**kw): out.append(dict(jd=t,kind=kind,planet=bodies[i][0],**kw))
    a=start; old=[pos(a,i) for i in range(9)]
    while a<start+days-1e-8:
        b=min(a+1/24,start+days); new=[pos(b,i) for i in range(9)]
        for i in range(9):
            for kind,n in [('sign',12),('nakshatra',27),('pada',108)]:
                w=360/n; x=int(old[i][0]/w); y=int(new[i][0]/w)
                if x!=y:
                    boundary=(y if wrap(new[i][0]-old[i][0])>0 else x)*w
                    t=root(a,b,lambda t:wrap(pos(t,i)[0]-boundary)); add(t,kind,i,index=y+1)
            if i>=2 and (old[i][1]<0)!=(new[i][1]<0):
                t=root(a,b,lambda t:pos(t,i)[1]); add(t,'retrograde' if new[i][1]<0 else 'direct',i)
        for i in limits:
            x,y=combustion(a,i),combustion(b,i)
            if (x<0)!=(y<0):
                add(root(a,b,lambda t:combustion(t,i)), "combustion_start" if y<0 else "combustion_end",i)
        for i,k in combinations(range(9),2):
            if (i,k)==(7,8): continue
            x=wrap(old[i][0]-old[k][0]); y=wrap(new[i][0]-new[k][0])
            if x*y<0 and abs(x-y)<180:
                t=root(a,b,lambda t:wrap(pos(t,i)[0]-pos(t,k)[0])); add(t,'conjunction',i,other=bodies[k][0],nakshatra=int(pos(t,i)[0]*27/360)+1)
        a=b; old=new
    return sorted(out,key=lambda e:e['jd'])
