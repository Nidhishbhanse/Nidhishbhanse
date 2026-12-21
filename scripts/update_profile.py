import base64,datetime as dt,html,json,os,pathlib,sys,urllib.request
from calendar_source import public_calendar,select_calendar
root=pathlib.Path(__file__).resolve().parents[1]
assets=root/'assets'
cache=root/'data/dashboard.json'
user='Nidhishbhanse'
names=['lockBox','media-library-web-application']
def fetch():
    q="""query($u:String!){user(login:$u){
    followers{totalCount}
    contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount contributionLevel}}}}
    repositories(first:100,privacy:PUBLIC,ownerAffiliations:[OWNER]){
    totalCount nodes{name pushedAt stargazerCount}}}}"""
    req=urllib.request.Request('https://api.github.com/graphql',json.dumps(dict(query=q,variables=dict(u=user))).encode(),{'Authorization':'Bearer '+os.environ['GITHUB_TOKEN'],'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=30) as f: result=json.load(f)
    if result.get('errors'): raise ValueError(result['errors'])
    u=result['data']['user']
    repos=u['repositories']
    if repos['totalCount']>100:
        raise ValueError('Repository count exceeds this profile’s 100-repository limit')
    api=[a for w in u['contributionsCollection']['contributionCalendar']['weeks'] for a in w['contributionDays']]
    labels=['NONE','FIRST_QUARTILE','SECOND_QUARTILE','THIRD_QUARTILE','FOURTH_QUARTILE']
    old=json.loads(cache.read_text()) if cache.exists() else {}
    baseline=json.loads((root/'data/reference.json').read_text())
    previous=old.get('days',{}) if old.get('source') else {}
    try:
        days,total=public_calendar(user)
        days,total,source=select_calendar(previous,days,total,'Public GitHub calendar',baseline)
    except (OSError,ValueError,KeyError) as exc:
        print('::warning::Public calendar unavailable or stale. Using API.',type(exc).__name__)
        days={x['date']:labels.index(x['contributionLevel']) for x in api}
        total=sum(x['contributionCount'] for x in api)
        days,total,source=select_calendar(previous,days,total,'API-visible activity',baseline)
    print(source,min(days),max(days),'active days',sum(bool(x) for x in days.values()),'total',total)
    return dict(updated=dt.datetime.now(dt.timezone.utc).date().isoformat(),days=days,total=total,source=source,mode='Contributions',repos=repos['totalCount'],followers=u['followers']['totalCount'],stars=sum(r['stargazerCount'] for r in repos['nodes']),updates={r['name']:r['pushedAt'][:10] for r in repos['nodes'] if r['name'] in names and r['pushedAt']})
src=root/'source'
d=json.loads(cache.read_text()) if '--offline' in sys.argv else fetch()
days=d['days']
live=d['mode']=='Contributions'
total=d['total']
def enc(p):return base64.b64encode((src/p).read_bytes()).decode()
teal='#1abc9c'
red='#e74c3c'
gold='#f0932b'
fg='#ecf0ef'
muted='#a5b2b0'
edge='#303938'
bg='#121415'
def box(x,y,w,h,c,r=0,extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" {extra}/>'
def text(x,y,s,size=19,c=fg,t=.1,bold=False,anchor='start'):
    s=html.escape(str(s))
    a=f'<text x="{x}" y="{y}" fill="{c}" font-size="{size}" font-weight="{600 if bold else 400}" text-anchor="{anchor}">{s}</text>'
    if t is None:return a
    return f'<g style="animation:write {max(.2,len(s)*.017):.3f}s steps({len(s)},end) {t}s both">{a}</g>'
def save(file,h,a,color=bg):
    heading='' if file!='profile' else "@font-face{font-family:Neon;font-weight:700;src:url(data:font/otf;base64,"+enc('neon-bold.otf')+") format('opentype')}"
    out=f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1060" height="{h}" viewBox="0 0 1060 {h}">
<style>@font-face{{font-family:Neon;src:url(data:font/otf;base64,{enc('neon.otf')}) format('opentype')}}{heading}
text{{font-family:Neon,'Monaspace Neon',monospace;letter-spacing:-.5px}}
g{{transform-box:fill-box}}
@keyframes write{{from{{clip-path:inset(0 100% 0 0) fill-box}}to{{clip-path:inset(0 0 0 0) fill-box}}}}
@keyframes settle{{0%,35%{{opacity:0}}52%{{opacity:.6;transform:translate(6px,0)}}62%{{transform:translate(-4px,0)}}80%,100%{{opacity:1;transform:none}}}}
@keyframes drop{{0%{{opacity:0;transform:translateY(-175px)}}27%,59%{{opacity:.9}}100%{{opacity:0;transform:translateY(164px)}}}}
@keyframes pop{{from{{opacity:0;transform:translateY(6px)}}to{{opacity:1;transform:none}}}}
@keyframes blink{{50%{{opacity:0}}}}
@media(prefers-reduced-motion:reduce){{*{{animation:none!important}}.matrix{{display:none}}}}
</style>
<rect x="1" y="1" width="1058" height="{h-2}" rx="13" fill="{color}" stroke="{edge}" stroke-width="2"/>{a}</svg>'''
    (assets/(file+'.svg')).write_text(out,encoding='utf-8')
def bar(cmd,tag):
    a=box(2,2,1056,46,'#192120',11)+box(2,34,1056,15,'#192120')+box(2,49,1056,1,edge)
    for i,c in enumerate([red,gold,teal]):a+=f'<circle cx="{24+18*i}" cy="25" r="5.5" fill="{c}"/>'
    return a+text(89,32,'nidhish@github:~$',18,fg,0,True)+text(282,32,cmd,18,teal,.28,True)+text(1034,31,tag,16,muted,.5,False,'end')
a=bar('whoami --verbose','README.md')
a+=text(24,82,'PORTRAIT / ASCII',16,teal)+text(397,82,'1960 × 1960',15,muted,.18,False,'end')+box(416,67,1,453,edge)
a+=f'<image x="15" y="103" width="390" height="390" style="animation:settle 1.45s both" xlink:href="data:image/png;base64,{enc("portrait.png")}"/>'
import random
rng=random.Random(977)
a+='<clipPath id="mask"><rect x="19" y="98" width="383" height="392"/></clipPath><g clip-path="url(#mask)" class="matrix">'
for i in range(27):
    a+=f'<g opacity="0" style="animation:drop .95s {rng.random()*.45:.3f}s both">'
    for j in range(10):
        a+=text(21+i*14,151+j*24,rng.choice('01:tsc+/#'),15,['#444','#666','#999','#ccc'][j//3],None)
    a+='</g>'
a+='</g>'+text(24,515,'github.com/Nidhishbhanse',18,muted,1.4)
a+=text(441,82,'SYSTEM.INFO',16,teal)+text(1034,82,'@Nidhishbhanse',17,muted,.3,False,'end')
a+='''<g style="animation:write .86s steps(14) .28s both"><text x="439" y="141" fill="#fff" style="font-family:Neon,'Monaspace Neon',monospace;font-size:59px;font-weight:700;letter-spacing:1px;stroke:white;stroke-width:1.05px">NIDHISH BHANSE</text></g>'''
a+=box(441,158,592,1,edge)
for i,(key,val) in enumerate([('Role','Computer Science Undergraduate'),('Host','Dakota State University'),('Minor','Artificial Intelligence / Machine Learning'),('Research','Post-Quantum Cryptography'),('Location','Madison, South Dakota'),('Tools','Python · C# · Git · Linux'),('Focus','Software Development · Secure Computing')]):
    y=187+i*32
    a+=text(441,y,key,19,'#76d5bd',.7+i*.19,True)+text(539,y,':',18,muted,None)+text(564,y,val,18.2,fg,.84+i*.19)
a+=box(441,399,592,1,edge)+text(441,428,'GITHUB.STATS',16,teal,1.8)+text(1034,428,d.get("updated",max(days)),16,muted,1.9,False,'end')
for i,(k,v,c) in enumerate([('PUBLIC REPOS',d['repos'],teal),('FOLLOWERS',d['followers'],gold),('REPO STARS',d['stars'],red)]):
    x=441+201*i
    a+=box(x,446,3,64,c)+text(x+16,486,v,36,fg,2+i*.12,True)+text(x+16,510,k,16,muted,2.05+i*.12)
save('profile',536,a)
for i,(name,desc,line,stack) in enumerate([
('lockBox','How can students see what affects password strength?','I built a Python workbench to compare strength estimates and inspect hashes.','Python · Tkinter'),
('School media library','How could students play music without internet access?','I hosted the library on school Wi-Fi so students could stream audio on iPads.','HTML · CSS · JavaScript')]):
    c=[red,teal][i]
    a=box(20,20,4,134,c)+text(44,43,'0'+str(i+1)+' /',18,c,.1,True)+text(114,44,name,25,fg,.23,True)
    a+=text(1018,42,stack+'   ↗',18,muted,.4,False,'end')+text(44,82,desc,20,'#8ae0cb',.5)+text(44,114,line,19,fg,.8)
    a+=text(44,151,('Last push' if live else 'Last indexed commit')+'  '+d['updates'].get(names[i],'unavailable'),16,muted,1.25)
    save('project'+str(i),174,a)
a=bar('ls ~/toolbox','LANGUAGES + TOOLS')
for i,(file,label) in enumerate(zip('cplusplus c csharp html5 css3 javascript python bash linux git vscode powershell'.split(),'C++ C C# HTML CSS JS Python Terminal Linux Git VSCode PS'.split())):
    x=57+i*86
    a+=f'<g style="animation:pop .32s {i*.075:.3f}s both">'+box(x-31,73,62,62,'#d5dedc' if file in ('linux','bash') else '#21292e',12)
    a+=f'<image x="{x-23}" y="81" height="46" width="46" xlink:href="data:image/svg+xml;base64,{enc("icons/"+file+".svg")}"/></g>'
    a+=text(x,160,label,16,fg,.34+i*.075,False,'middle')
save('tools',184,a)
a=bar('cat ~/research/sri.md','RESEARCH')
a+=text(28,93,'Post-Quantum Cryptography',28,fg,.28,True)+text(28,129,'Student Mentored Research Initiative · Dakota State University',19,'#89d8c6',.5)
a+=text(28,166,'I studied cryptographic models with a faculty mentor and presented my research',19,fg,.85)+text(28,193,'at the 2026 DSU Research Symposium.',19,fg,1.5)
save('research',221,a)
a=bar('cat ~/learning.log','WHAT I’M LEARNING')
for i,(topic,line) in enumerate([('Data structures','Comparing algorithms for searching and sorting.'),('Object-oriented design','Building a C# study planner with a focus timer.'),('AI and machine learning','Studying statistics and data analysis.'),('Secure computing','Exploring password strength and hashing in Python.')]):
    a+=text(26,87+35*i,topic,18.5,'#87d7c5',.3+i*.22,True)+text(317,87+35*i,line,18.5,fg,.6+i*.22)
save('learning',221,a)
# A streak counts consecutive dates in the displayed UTC window.
run=best=0
for k in sorted(days):
    run=run+1 if days[k]>0 else 0
    best=max(run,best)
a=box(2,2,1056,43,'#2a2b2c',10)+box(2,32,1056,14,'#2a2b2c')
a+=box(19,13,28,21,'#2362af',3)+text(21,29,'>_',17,fg,None,True)+text(530,30,'Windows PowerShell',17,fg,0,False,'middle')+text(946,29,'–   □   ×',17,muted,None)
prompt=r'C:\GitHub\Nidhishbhanse>'
def ps(y,t):
    return text(24,y,'PS',17,'#d575c9',t)+text(56,y,prompt,17,'#f1d080',t+.07)
a+=ps(80,.1)+text(310,80,'./activity --user Nidhishbhanse --year',17,fg,.5)
a+=text(24,113,'[OK] '+d['source'],17,'#6ed99b',1)+text(1034,113,min(days)+'  →  '+max(days),17,muted,1,False,'end')
colors=['#1c252e','#16376b','#2058b6','#2886e0','#62dada']
start=dt.date.fromisoformat(min(days))
start-=dt.timedelta(days=(start.weekday()+1)%7)
for j,label in enumerate('Sun Mon Tue Wed Thu Fri Sat'.split()):
    a+=text(24,175+j*20,label,15,fg,.9)
prev=-4
for k,v in sorted(days.items()):
    date=dt.date.fromisoformat(k)
    w,j=divmod((date-start).days,7)
    x=78+w*min(18,945//max(1,(dt.date.fromisoformat(max(days))-start).days//7))
    if date.day==1 and w-prev>=3 and w<=51:
        a+=text(x,146,date.strftime('%b'),15,fg,1)
        prev=w
    level=v
    a+=box(x,163+j*20,13,13,colors[level],2,f'style="animation:pop .24s {1+w*.018:.3f}s both;transform-box:fill-box"')
a+=text(24,335,(f'{total} contributions  ·  ' if total is not None else '')+f'{sum(v>0 for v in days.values())} active days',18,fg,1.55)
a+=text(764,334,'Less',16,muted,1.55)+text(988,334,'More',16,muted,1.55)
for i,c in enumerate(colors):a+=box(828+i*28,321,15,15,c,2)
a+=text(24,366,f'Streak ending {max(days)}   {run}d     /     Longest in window   {best}d',17,'#74dadd',1.75)+ps(404,2.1)+box(309,389,10,19,fg,0,'style="animation:blink 1.1s steps(2) infinite"')
save('activity',426,a,'#0c0c0c')
cache.write_text(json.dumps(d,indent=2,sort_keys=True)+'\n')
