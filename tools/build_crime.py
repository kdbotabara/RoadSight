#!/usr/bin/env python3
"""Violent crime per 100,000 residents by US county, from the FBI's agency-level reports for 2024 and 2025.

Usage: build_crime.py DATA_DIR INDEX_HTML     (rewrites CRIME_RAW in INDEX_HTML)

DATA_DIR holds:
  reta-2024.zip, reta-2025.zip   FBI Crime Data Explorer, Master File Downloads > Return A (every agency, by month)
  participation.csv              FBI rcn/RCN_Agency_Participation_2024_2025.csv (months each agency reported)
  agencies/XX.json               FBI https://cde.ucr.cjis.gov/LATEST/agency/byStateAbbr/XX (each agency's county), 50 states + DC
    FBI files come through https://cde.ucr.cjis.gov/LATEST/s3/signedurl?key=master_files/reta/reta-2025.zip
  co-est2025-alldata.csv         Census county population estimates (www2.census.gov/programs-surveys/popest)
  sub-est2021_9.csv              Census 2021 town list for Connecticut (towns to the old counties the map draws)
  counties-10m.json              us-atlas county shapes (names and FIPS codes)
To move to a new year, change the years below and check the results against the FBI's published Table 8.

Method: agencies are added up by county; a city in several counties is split by where its residents live. Violent crime is murder,
rape, robbery and aggravated assault. An agency counts for a year if it reported 6 months or more (scaled to 12). A county's rate is
crimes divided by the residents of the agencies that reported, for each year in which they cover at least 80% of the county.
Counties without such a year, or whose figure isn't believable (under 40% of an older figure of 200 or more, or near zero in a
sizeable county; some agencies file all 12 months but leave most crimes out), keep the older figure
(crime_2014_2016.txt: County Health Rankings 2022, FBI data for 2014 and 2016) and are marked "o".

Output: FIPS:rate, or FIPS:rate,COVERAGE[,city that didn't report] when under 98% covered; FIPS:rate,o for an older figure.
"""
import zipfile,json,glob,csv,collections,re,os,sys,statistics as S
PAGE=os.path.abspath(sys.argv[2]);HERE=os.path.dirname(os.path.abspath(__file__));os.chdir(sys.argv[1])
def num(s):
    s=s.strip()
    if not s:return 0
    l=s[-1]
    if l.isdigit():return int(s) if s.lstrip('-').isdigit() else 0
    if l=='}':return -int(s[:-1]+'0')
    if 'J'<=l<='R':return -int((s[:-1] or '')+str(ord(l)-73))
    if l=='{':return int(s[:-1]+'0')
    if 'A'<=l<='I':return int(s[:-1]+str(ord(l)-64))
    return 0
def read(y):
    z=zipfile.ZipFile(f'reta-{y}.zip');D={}
    with z.open(z.namelist()[0]) as f:
        for L in f:
            s=L.decode('latin1').rstrip('\r\n')
            if len(s)<7000:continue
            o=s[3:10];pops=[(num(s[44+15*k:53+15*k]),s[53+15*k:56+15*k].strip()) for k in range(3)]
            m=[]
            for k in range(12):
                b=s[305+590*k:305+590*(k+1)]
                a=[num(b[157+5*j:162+5*j]) for j in range(28)]
                m.append((b[:2],b[2:8],b[8:17],a[0],a[2],a[5],a[10],a[15],a[10]-a[15]))
            old=D.get(o)
            if old:   # a campus or other small agency sharing the city's 7-character code: keep the city's record, add the counts
                a_,b_=(old['m'],m);m2=[tuple(list((x if x[0] is not None else z)[:3])+[x[i]+z[i] for i in range(3,9)]) for x,z in zip(a_,b_)]
                if sum(p for p,_ in old['pops'])>=sum(p for p,_ in pops):old['m']=m2;continue
                m=m2
            D[o]={'st':s[1:3],'grp':s[10:12],'yr':s[13:15],'hdr':s[21:44],'pops':pops,'name':s[120:150],'m':m}
    return D
ST={'AL':'01','AK':'02','AZ':'04','AR':'05','CA':'06','CO':'08','CT':'09','DE':'10','DC':'11','FL':'12','GA':'13','HI':'15','ID':'16','IL':'17','IN':'18','IA':'19','KS':'20','KY':'21','LA':'22','ME':'23','MD':'24','MA':'25','MI':'26','MN':'27','MS':'28','MO':'29','MT':'30','NE':'31','NV':'32','NH':'33','NJ':'34','NM':'35','NY':'36','NC':'37','ND':'38','OH':'39','OK':'40','OR':'41','PA':'42','RI':'44','SC':'45','SD':'46','TN':'47','TX':'48','UT':'49','VT':'50','VA':'51','WA':'53','WV':'54','WI':'55','WY':'56'}
ab={v:k for k,v in ST.items()}
g=json.load(open('counties-10m.json'))['objects']['counties']['geometries']
GEO={str(x['id']).zfill(5):x['properties']['name'] for x in g if str(x['id']).zfill(5)[:2] in ab}
n=lambda s:re.sub(r'[^A-Z]','',re.sub(r'\bSAINTE?\b','ST',s.upper().replace('Ñ','N').replace('É','E')))
CEN={};full={}
for r in csv.DictReader(open('co-est2025-alldata.csv',encoding='latin1')):
    if r['SUMLEV']=='050':CEN[r['STATE']+r['COUNTY']]=(int(r['POPESTIMATE2024']),int(r['POPESTIMATE2025']));full[r['STATE']+r['COUNTY']]=r['CTYNAME']
byname=collections.defaultdict(list)
for f,nn in GEO.items():
    byname[(f[:2],n(nn))].append(f)
def find(st,name):
    s=ST[st];N=n(name);c=byname.get((s,N),[])
    if len(c)==1:return c[0]
    if len(c)>1:return [f for f in c if int(f[2:])<500][0]
    m=re.match(r'(.*?) ?(CITY|COUNTY|PARISH|BOROUGH|CENSUS AREA|MUNICIPALITY)$',name.upper())
    if m:
        c=byname.get((s,n(m[1])),[])
        if c:return sorted(c)[-1] if m[2]=='CITY' else sorted(c)[0]
    return None
A={};miss=collections.Counter()
for p in glob.glob('agencies/*.json'):
    for L in json.load(open(p)).values():
        for a in L:
            c=[find(a['state_abbr'],x.strip()) for x in re.split('[,;]',a['counties'] or '')]
            for x,y in zip(re.split('[,;]',a['counties'] or ''),c):
                if not y:miss[(a['state_abbr'],x.strip())]+=1
            k7=a['ori'][:7]
            if k7 in A and a['agency_type_name'] not in('City','County'):continue
            A[k7]=(a['state_abbr'],[x for x in c if x],a['agency_name'],a['agency_type_name'])
M={'2024':{},'2025':{}}
for r in csv.DictReader(open('participation.csv',encoding='utf-8-sig')):q=M[r['Data year']];q[r['ORI'][:7]]=max(q.get(r['ORI'][:7],0),int(r['Total months'])) if not r['ORI'].endswith('00') else 100+int(r['Total months'])
M={y:{o:v%100 for o,v in q.items()} for y,q in M.items()}
R={y:read(y) for y in M}
v=collections.defaultdict(collections.Counter)
for o,d in R['2025'].items():
    a=A.get(o)
    if a and len(a[1])==1 and d['pops'][0][0] and d['pops'][0][1].strip('0') and not d['pops'][1][0]:v[(a[0],d['pops'][0][1].zfill(3))][a[1][0]]+=1
TOWN={}
for r in csv.DictReader(open('sub-est2021_9.csv',encoding='latin1')):
    if r['SUMLEV']=='061':TOWN[n(re.sub(r' town$','',r['NAME']))]='09'+r['COUNTY']
for s_,f_ in {'NAUGATUCK':'09009','GROTONCITY':'09011','GROTONLONGPOINT':'09011','GROTONTOWN':'09011','WINSTED':'09005','WINCHESTER':'09005','WILLIMANTIC':'09015'}.items():TOWN[s_]=f_
for o,a in list(A.items()):
    if a[0]=='CT' and a[3]=='City':
        t=n(re.sub(r' Police.*','',a[2]));
        if t in TOWN:A[o]=(a[0],[TOWN[t]],a[2],a[3])
        else:print('CT town?',a[2])
    if a[0]=='DC':A[o]=(a[0],['11001'],a[2],a[3])
CODE={k:c.most_common(1)[0][0] for k,c in v.items()}
OUT={}
log=collections.Counter();GONE=collections.defaultdict(list)
NYC=['36005','36047','36061','36081','36085']
for y in M:
    C=collections.defaultdict(lambda:[0.,0.,0.,0]) # covered pop, total pop, offences, agencies
    for o,d in R[y].items():
        a=A.get(o);st=a[0] if a else None
        pops=[(p,c.zfill(3)) for p,c in d['pops'] if p>0];tot=sum(p for p,_ in pops)
        viol=sum(x[3]+x[4]+x[5]+x[8] for x in d['m']);mo=M[y].get(o,0)
        if not a or M[y].get(o) is None:   # small towns whose crimes another agency reports: same county and months as that agency
            cov=d['hdr'][2:9].strip()
            if cov and cov in A:a=(A[cov][0],A[cov][1],d['name'],'City');st=a[0];mo=M[y].get(cov,0)
        if not a:
            if tot or viol:log[y+' no agency record pop']+=tot;log[y+' no agency record viol']+=viol
            continue
        if o=='NY03030':sh=[(f,CEN[f][int(y)-2024]) for f in NYC]
        elif tot:
            sh=[((CODE.get((st,c)) if c.strip('0') else None) or (a[1][k] if k<len(a[1]) else None),p) for k,(p,c) in enumerate(pops)]
            if any(f is None for f,_ in sh):log[y+' pop unplaced']+=sum(p for f,p in sh if f is None);sh=[x for x in sh if x[0]]
        else:sh=[(f,1) for f in a[1]]
        if not sh:log[y+' viol unplaced']+=viol;continue
        T=sum(p for _,p in sh);use=mo>=6;sc=12/mo if use else 0
        for f,p in sh:
            c=C[f]
            if tot:
                c[1]+=p*(tot/T if o=='NY03030' else 1)
                if use:c[0]+=p*(tot/T if o=='NY03030' else 1)
            if not use and tot and y=='2025' and p>=3000 and a[3]=='City':GONE[f].append((p,re.sub(r' (Police|Division|Department|Township Police).*','',a[2]).strip().title() if a[2].isupper() else re.sub(r' (Police|Division of|Department).*','',a[2]).strip()))
            if use:c[2]+=viol*sc*p/T;c[3]+=1
    OUT[y]=C

OLD=dict((a,int(b)) for a,b in (x.split(':') for x in open(os.path.join(HERE,'crime_2014_2016.txt')).read().split()))
OUTP={};why=collections.Counter();DOUBT=[]
for f in sorted(GEO):
    ys={}
    for i,y in enumerate(M):
        c=OUT[y].get(f)
        if c and c[0]:pop=max(c[1],CEN[f][i] if f in CEN else 0);ys[y]=(c[0],c[2],min(1,c[0]/pop),pop)
    g=[v for v in ys.values() if v[2]>=.8];old=OLD.get(f)
    if g:
        rate=sum(v[1] for v in g)/sum(v[0] for v in g)*1e5;cov=sum(v[2] for v in g)/len(g);big=max(v[3] for v in g)
        doubt=old is not None and old>=200 and rate<.4*old or rate==0 and big>5000 or rate<15 and big>20000
        if not doubt:
            m=max(GONE.get(f,[(0,'')]));OUTP[f]=f'{round(rate)}'+(f',{round(cov*100)}'+(f',{m[1]}' if m[1] else '') if cov<.98 else '');why['new']+=1;continue
        DOUBT.append((big,GEO[f],ab[f[:2]],round(rate),old))
    if old is not None:OUTP[f]=f'{old},o';why['older, doubtful' if g else 'older, too few reports']+=1
    else:why['none']+=1
raw=';'.join(f+':'+v for f,v in OUTP.items());assert "'" not in raw.replace("'",'\u2019')
raw=raw.replace("'",'\u2019')
s=open(PAGE,encoding='utf8').read();s,k=re.subn(r"CRIME_RAW='[^']*'",lambda _:f"CRIME_RAW='{raw}'",s);assert k==1
open(PAGE,'w',encoding='utf8').write(s)
vals=[int(v.split(',')[0]) for v in OUTP.values()];new=[int(v.split(',')[0]) for v in OUTP.values() if not v.endswith(',o')]
print(dict(why),'median all',S.median(vals),'median new',S.median(new),'bytes',len(raw));print('doubtful',sorted(DOUBT,reverse=True)[:45])
