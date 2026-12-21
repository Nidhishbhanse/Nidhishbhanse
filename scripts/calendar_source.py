"""Read the same date and intensity attributes GitHub displays to visitors."""
from html.parser import HTMLParser
import urllib.request,datetime as dt,re
class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells={}
        self.words=[]
    def handle_data(self,data):
        self.words.append(data.strip())
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'data-date' in a and 'data-level' in a:
            day=dt.date.fromisoformat(a['data-date']).isoformat()
            level=int(a['data-level'])
            if level not in range(5):raise ValueError('Unknown contribution level')
            self.cells[day]=level
def parse(page):
    p=Calendar()
    p.feed(page)
    days=sorted(p.cells)
    if not 350<=len(days)<=372 or (dt.date.fromisoformat(days[-1])-dt.date.fromisoformat(days[0])).days+1!=len(days):
        raise ValueError('Missing or incomplete GitHub calendar. Keeping previous render.')
    m=re.search(r'([0-9][0-9,]*)\s+contributions?\s+in\s+the\s+last\s+year', ' '.join(p.words),re.I)
    total=int(m[1].replace(',','')) if m else None
    if total is not None and total<sum(v>0 for v in p.cells.values()):raise ValueError('Invalid total')
    return p.cells,total
def public_calendar(user):
    req=urllib.request.Request(f'https://github.com/users/{user}/contributions',headers={'User-Agent':'GitHub-Profile-Calendar','Accept-Language':'en-US'})
    with urllib.request.urlopen(req,timeout=25) as f:
        return parse(f.read().decode())

def validate(days,total):
    keys=sorted(days)
    if not 350<=len(keys)<=372 or (dt.date.fromisoformat(keys[-1])-dt.date.fromisoformat(keys[0])).days+1!=len(keys):
        raise ValueError('Invalid calendar range')
    for k,v in days.items():
        if dt.date.fromisoformat(k).isoformat()!=k or v not in range(5):
            raise ValueError('Invalid calendar cell')
    if total is not None and total<sum(v>0 for v in days.values()):
        raise ValueError('Invalid contribution total')

def select_calendar(previous,days,total,source,baseline):
    validate(days,total)
    if previous and max(days)<max(previous):
        raise ValueError('Calendar is older than last success')
    # Keep only dates inside this rolling window. The snapshot contains levels,
    # never individual counts. Avoid counting shifted dates twice.
    cutoff=baseline['through']
    known={k:v for k,v in baseline['active'].items() if k in days}
    gap=any(not days[k] for k in known)
    if gap:
        days={k:(known.get(k,0) if k<=cutoff else v) for k,v in days.items()}
        total=None
        source='Snapshot + '+('public updates' if source.startswith('Public') else 'API updates')
        print('::warning::Historical days missing. Using the dated reference through '+cutoff+' and fresh dates after it. Total omitted.')
    if source.startswith(('API','Snapshot')):
        for k,v in previous.items():
            if k>cutoff and k in days and v and not days[k]:
                days[k]=v
                source='Saved dates + limited updates'
                total=None
                print('::warning::Retained an active day missing from the limited response.')
    return days,total,source
