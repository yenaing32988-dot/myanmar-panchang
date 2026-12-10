from datetime import datetime,timedelta
NAMES=['ကိတ်','သောကြာ','နေ','လ','အင်္ဂါ','ရာဟု','ကြာသပတေး','စနေ','ဗုဒ္ဓဟူး']
YEARS=[7,20,6,10,7,18,16,19,17]
YEAR=365.25

def calculate(moon,birth,at):
    x=(moon%360)*27/360; lord=int(x)%9
    start=birth-timedelta(days=(x%1)*YEARS[lord]*YEAR)
    if at<birth: raise ValueError('Reference time precedes birth')
    cycle=timedelta(days=120*YEAR)
    start+=cycle*((at-start)//cycle)
    def periods(start,end,lord,depth):
        rows=[]; a=start
        for i in range(9):
            k=(lord+i)%9
            b=end if i==8 else a+(end-start)*(YEARS[k]/120)
            row=dict(lord=NAMES[k],start=a.isoformat(timespec='seconds'),end=b.isoformat(timespec='seconds'),active=a<=at<b)
            if row['active']:
                row['remaining_seconds']=(b-at).total_seconds()
                if depth<5: row['children']=periods(a,b,k,depth+1)
            rows.append(row); a=b
        return rows
    return periods(start,start+cycle,lord,1)
