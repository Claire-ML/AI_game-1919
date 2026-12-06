import pandas as pd, json, re, sys
D=sys.argv[1]; OUT=sys.argv[2]
e=pd.read_csv(f'{D}/ev.csv');l=pd.read_csv(f'{D}/link.csv');p=pd.read_csv(f'{D}/place.csv')
p=p.dropna(subset=['x좌표값','y좌표값'])
lp=l.merge(p[['세부장소아이디','x좌표값','y좌표값']],left_on='place_id',right_on='세부장소아이디')
byev=lp.groupby('demons_id')[['x좌표값','y좌표값']].mean()
p['c1']=p['행정구역코드'].astype(str).str.split(';').str[0]
bymyeon=p.groupby('c1')[['x좌표값','y좌표값']].mean()
p['c0']=p['c1'].str.split('_').str[0]
bygun=p.groupby('c0')[['x좌표값','y좌표값']].mean()
m=e[(e['기본유형']=='시위')&(e['시위_시작일자']>='1919-03-01')&(e['시위_시작일자']<='1919-05-99')].copy()
def day(s):
    y,mo,d=s.split('-');mo=int(mo);d=int(d);base={3:0,4:31,5:61}[mo]
    return (base+(30 if mo==3 else 29 if mo==4 else 30),1) if d==99 else (base+d-1,0)
recs=[];abroad=0;nocoord=0
for _,r in m.iterrows():
    code=str(r['시위_행정구역코드']).split(';')[0]
    if code.startswith('X'): abroad+=1;continue
    if r['아이디'] in byev.index: x,y=byev.loc[r['아이디']];q=0
    elif code in bymyeon.index: x,y=bymyeon.loc[code];q=1
    elif code.split('_')[0] in bygun.index: x,y=bygun.loc[code.split('_')[0]];q=2
    else: nocoord+=1;continue
    dd,unk=day(r['시위_시작일자'])
    fired=1 if isinstance(r['탄압유형'],str) and '발포' in r['탄압유형'] else 0
    prov='Z' if code.startswith('Z') else code[0]
    nm=re.sub(r'\s+',' ',str(r['사건명'])).strip()
    recs.append([dd,round(float(x),3),round(float(y),3),int(r["참가자수_최대"]),int(r["참가자수_최소"]),int(r["사망자수_합계_최대"]),int(r["사망자수_합계_최소"]),fired,prov,unk,nm,q])
recs.sort(key=lambda a:a[0])
meta={"source":"국사편찬위원회 삼일운동데이터베이스 사건정보·세부장소·사건-세부장소 연결정보(2026-04-10 제공)","n":len(recs),"abroad":abroad,"nocoord":nocoord,
 "fields":["day(0=3.1,31=4.1,61=5.1)","lon","lat","pmax","pmin","dmax","dmin","fired","prov","dayUnknown","name","locQuality(0=세부장소,1=면평균,2=군평균)"]}
open(OUT,'w',encoding='utf-8').write("/* "+meta["source"]+" · 출처를 명시해야 하는 자료입니다 */\nwindow.SAMIL="+json.dumps({"meta":meta,"ev":recs},ensure_ascii=False,separators=(',',':'))+";\n")
import collections
print(meta['n'],'domestic; abroad',abroad,'nocoord',nocoord)
c=collections.Counter(r[8] for r in recs);print(dict(c))
print('pmax sum',sum(r[3] for r in recs),'pmin',sum(r[4] for r in recs),'dmax',sum(r[5] for r in recs),'dmin',sum(r[6] for r in recs),'fired',sum(r[7] for r in recs),'unk',sum(r[9] for r in recs))
