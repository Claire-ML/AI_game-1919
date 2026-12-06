import pandas as pd, json, re, math, sys, collections
import hanja
D=sys.argv[1];OUT=sys.argv[2]
p=pd.read_csv(f'{D}/place.csv').dropna(subset=['x좌표값','y좌표값'])
p['c1']=p['행정구역코드'].astype(str).str.split(';').str[0]
NORM=str.maketrans({'竝':'並','豊':'豐','寳':'寶'})
nk=lambda s:str(s).translate(NORM)
p['nk']=p['명칭'].map(nk)
inst=p[p['명칭'].fillna('').str.contains('憲兵|駐在所|警察署|分遣所|分隊|派出所|警務部')]
myc=p.groupby('c1')[['x좌표값','y좌표값']].mean()
p['c0']=p['c1'].str.split('_').str[0];gc=p.groupby('c0')[['x좌표값','y좌표값']].mean()
def pos(name,code):
    code=str(code).split(';')[0].strip();my='_'.join(code.split('_')[:2]);g=code.split('_')[0]
    k=nk(name)
    if '?' in k:
        rx=re.compile('^'+re.escape(k).replace('\\?','.')+'$')
        c=inst[(inst['nk'].map(lambda v:bool(rx.match(str(v)))))&(inst['c1'].str.startswith(g))]
    else: c=inst[(inst['nk']==k)&(inst['c1'].str.startswith(g))]
    if len(c): r=c.iloc[0];return r['y좌표값'],r['x좌표값'],2,r['명칭']
    if my in myc.index: r=myc.loc[my];return r['y좌표값'],r['x좌표값'],1,None
    if g in gc.index: r=gc.loc[g];return r['y좌표값'],r['x좌표값'],0,None
    return None
def active(s,e): return str(s)<='1919-05-31' and (str(e) in ('nan','None','') or str(e)>'1919-03-01')
def ko(s):
    s=re.sub(r'\[.*?\]','',str(s)).replace('?','○')
    try: return hanja.translate(s,'substitution')
    except Exception: return s
out=[];miss=collections.Counter();cnt=collections.Counter()
hb=pd.read_csv(f'{D}/hb_clean.csv',dtype=str)
for _,r in hb.iterrows():
    if not active(r['설치일자(추정)'],r['폐지일자(추정)']) or r['기구유형'] in ('헌병대사령부',):continue
    q=pos(r['기구명'],r['설치장소코드'])
    if not q: miss['h']+=1;continue
    out.append(['h',r['기구유형'],ko(q[3] or r['기구명']),round(q[0],4),round(q[1],4),q[2]]);cnt['헌병 '+r['기구유형']]+=1
po=pd.read_csv(f'{D}/police_clean.csv',dtype=str)
for _,r in po.iterrows():
    if not active(r['설치일자(추정)'],r['폐지일자(추정)']) or r['기구유형']=='경무총감부':continue
    q=pos(r['기구명'],r['설치장소코드'])
    if not q: miss['p']+=1;continue
    out.append(['p',r['기구유형'],ko(q[3] or r['기구명']),round(q[0],4),round(q[1],4),q[2]]);cnt['경찰 '+r['기구유형']]+=1
ar=pd.read_csv(f'{D}/army_clean.csv',dtype=str)
for _,r in ar.iterrows():
    if str(r['기구위치코드'])=='nan':miss['a']+=1;continue
    q=pos('__none__',r['기구위치코드'])
    if not q: miss['a']+=1;continue
    out.append(['a' if r['상주_임시구분']!='임시파견대' else 't',str(r['부대등급']),ko(r['기구명칭']),round(q[0],4),round(q[1],4),q[2]]);cnt['군대 '+r['상주_임시구분']]+=1
meta={"source":"국사편찬위원회 삼일운동데이터베이스 탄압기구(헌병 2020-01-31, 경찰·군대 2019-03-04 제공)","note":"1919년 3~5월에 존재한 기구. 위치 정밀도 2=세부장소 좌표, 1=면 중심, 0=군 중심","counts":dict(cnt),"missing":dict(miss)}
open(OUT,'w',encoding='utf-8').write("/* "+meta['source']+" · 출처를 명시해야 하는 자료입니다 */\nwindow.REPRESS="+json.dumps({"meta":meta,"items":out},ensure_ascii=False,separators=(',',':'))+";\n")
print(json.dumps(meta,ensure_ascii=False,indent=0));print('precision',collections.Counter((o[0],o[5]) for o in out))
