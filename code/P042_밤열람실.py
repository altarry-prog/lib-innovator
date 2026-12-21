"""P042 평일 밤 열람실 좌석 이용률 — 열람실 실시간 한 장면(2026-12-01 20:24).
원천(공개, 이용허락범위 제한 없음): gov-lib-data
  SEAT = data/dg/15142580-4-rlt-rdrm-info-v2/list.csv (rlt_rdrm_info_v2, 289줄, 수집 2026-12-01)
  INFO = data/dg/15142580-2-info-v2/list.csv (info_v2 관 정보, 235줄, 수집 2026-12-01)
  INFO2 = data/reading-rooms/list.csv (같은 info_v2, 2026-12-15 수집, 교차 확인용)
정의:
  장면 = totDt 앞 12자리 == '202612012024'. 열쇠 = (lclgvNm, pblibId) 로 관, (lclgvNm, pblibId, rdrmId) 로 방.
  이용률 = useSeatCnt / tseatCnt. 판A(0석 넣음)=장면 방 전부(tseatCnt>0), 판B(0석 뺌)=useSeatCnt>0 인 방만.
  좌석가중 = sum(use)/sum(tseat). 실단위 = 방마다 이용률의 중앙값·사분위. 관단위 = 관마다 sum(use)/sum(tseat) 의 분포.
  방 종류(rdrmNm+rdrmTypeNm 글자): '노트북' 들어가면 노트북 / 'DVD','검색','자료실','장애' 들어가면 기타 / 나머지 일반.
  운영 판정: 관 정보 wkdyOperBgngTm<=장면시각(그 줄 totDt 의 HHMMSS) < wkdyOperEndTm 이면 '열려야 함'. 시각이 6자리 숫자 아니면 '모름'.
    휴관 가능성: clsrInfoExpln 에 '매주 화'·'화요일'(앞에 주차 없음)·'첫째 주 화'·'첫째주 화'·'1주 화' 가 들어가면 표시(2026-12-01 은 첫째 화요일).
"""
import csv, re, statistics as S, collections as C, sys, json
G='/home/claude/gov-lib-data/'
SEAT=G+'data/dg/15142580-4-rlt-rdrm-info-v2/list.csv'
INFO=G+'data/dg/15142580-2-info-v2/list.csv'
INFO2=G+'data/reading-rooms/list.csv'
OUT='/home/claude/lib-innovator/lab/board/P042/P042_장면_방목록.csv'
rd=lambda p:list(csv.DictReader(open(p,encoding='utf-8-sig')))
seat=rd(SEAT); info=rd(INFO); info2=rd(INFO2)
print('재현: SEAT 줄',len(seat),'지자체',len({x['lclgvNm'] for x in seat}),'| INFO 줄',len(info),'지자체',len({x['lclgvNm'] for x in info}),'| INFO2 줄',len(info2))
print('pblibId 가짓수(INFO)',len({x['pblibId'] for x in info}))
print('totDt 분(앞12):',C.Counter(x['totDt'][:12] for x in seat).most_common())
keys=C.Counter((x['lclgvNm'],x['pblibId'],x['rdrmId']) for x in seat); print('방 열쇠 겹침',sum(1 for v in keys.values() if v>1))
I={(x['lclgvNm'],x['pblibId']):x for x in info}
sc=[x for x in seat if x['totDt'][:12]=='202612012024']
print('장면 방',len(sc),'관',len({(x['lclgvNm'],x['pblibId']) for x in sc}),'지자체',len({x['lclgvNm'] for x in sc}),'초 범위',min(x['totDt'] for x in sc),max(x['totDt'] for x in sc))
# 장면 밖 줄이 같은 관에 섞였나
scl={(x['lclgvNm'],x['pblibId']) for x in sc}
print('장면 밖 32줄 중 장면 관에 속한 줄',sum(1 for x in seat if x['totDt'][:12]!='202612012024' and (x['lclgvNm'],x['pblibId']) in scl))
n=lambda v:int(v) if v.strip()!='' else None
def kind(x):
    s=x['rdrmNm']+x['rdrmTypeNm']
    if '노트북' in s: return '노트북'
    if any(k in s for k in ('DVD','검색','자료실','장애')): return '기타'
    return '일반'
rows=[]
for x in sc:
    t,u=n(x['tseatCnt']),n(x['useSeatCnt'])
    lib=I.get((x['lclgvNm'],x['pblibId']))
    hm=x['totDt'][8:14]
    b=lib['wkdyOperBgngTm'].strip() if lib else ''; e=lib['wkdyOperEndTm'].strip() if lib else ''
    if lib and re.fullmatch(r'\d{6}',b) and re.fullmatch(r'\d{6}',e):
        op='열려야 함' if b<=hm<e else '닫혀야 함'
    else: op='모름'
    cl=lib['clsrInfoExpln'] if lib else ''
    hol='예' if re.search(r'매주\s*화|(^|[^주])화요일|첫\s*째\s*주\s*화|1\s*주\s*화',cl) else ''
    rows.append(dict(시도지자체=x['lclgvNm'],pblibId=x['pblibId'],관=x['pblibNm'],rdrmId=x['rdrmId'],방=x['rdrmNm'],종류=kind(x),tseat=t,use=u,rmnd=n(x['rmndSeatCnt']),
        이용률=round(u/t,4) if t else '',평일개관=b,평일폐관=e,운영판정=op,휴관문구_화요일=hol,관붙음='예' if lib else '아니오',totDt=x['totDt']))
print('관 정보에 안 붙은 장면 방',sum(r['관붙음']=='아니오' for r in rows))
print('tseat 0 또는 빈칸',sum(1 for r in rows if not r['tseat']),'| use 빈칸',sum(r['use'] is None for r in rows))
print('tseat != use+rmnd',sum(1 for r in rows if r['tseat'] and r['rmnd'] is not None and r['tseat']!=r['use']+r['rmnd']))
V=[r for r in rows if r['tseat']]
def summ(name,rs):
    if not rs: print(name,'없음'); return
    T=sum(r['tseat'] for r in rs); U=sum(r['use'] for r in rs)
    q=[r['use']/r['tseat'] for r in rs]
    qs=S.quantiles(q,n=4,method='inclusive') if len(q)>1 else [q[0]]*3
    libs=C.defaultdict(lambda:[0,0])
    for r in rs: libs[(r['시도지자체'],r['pblibId'])][0]+=r['use']; libs[(r['시도지자체'],r['pblibId'])][1]+=r['tseat']
    lq=[a/b for a,b in libs.values()]
    lqs=S.quantiles(lq,n=4,method='inclusive') if len(lq)>1 else [lq[0]]*3
    print(f"{name}: 방 {len(rs)} 관 {len(libs)} | 좌석가중 {U}/{T} = {U/T:.4f} | 방단위 중앙 {S.median(q):.4f} Q1 {qs[0]:.4f} Q3 {qs[2]:.4f} 평균 {S.mean(q):.4f} | 관단위 중앙 {S.median(lq):.4f} Q1 {lqs[0]:.4f} Q3 {lqs[2]:.4f}")
A=V; B=[r for r in V if r['use']>0]
print('0석 방',sum(1 for r in V if r['use']==0))
summ('판A 0석 넣음',A); summ('판B 0석 뺌',B)
for k in ('일반','노트북','기타'):
    summ(f'판A {k}',[r for r in A if r['종류']==k]); summ(f'판B {k}',[r for r in B if r['종류']==k])
# 0석 방이 관 단위로 몰렸나
z=C.Counter((r['시도지자체'],r['pblibId']) for r in V if r['use']==0); al=C.Counter((r['시도지자체'],r['pblibId']) for r in V)
print('0석 방이 있는 관',len(z),'그중 모든 방이 0석인 관',sum(1 for k in z if z[k]==al[k]),'(그 방 수',sum(z[k] for k in z if z[k]==al[k]),')')
print('모든 방 0석 관의 지자체',C.Counter(k[0] for k in z if z[k]==al[k]).most_common())
# 운영 판정
print('운영판정(방)',C.Counter(r['운영판정'] for r in V))
for o in ('열려야 함','닫혀야 함','모름'):
    rs=[r for r in V if r['운영판정']==o]
    print(f'  {o}: 방 {len(rs)}, 이용>0 {sum(r["use"]>0 for r in rs)}, 이용0 {sum(r["use"]==0 for r in rs)}'); summ('    '+o+' 판A',rs)
print('폐관 시각 분포(장면 방)',C.Counter(r['평일폐관'] for r in V).most_common())
hol=[r for r in V if r['휴관문구_화요일']]
print('화요일 휴관 문구 관',len({(r['시도지자체'],r['pblibId']) for r in hol}),'방',len(hol),'이용>0 방',sum(r['use']>0 for r in hol),sorted({(r['관'],next(i['clsrInfoExpln'] for i in info if (i['lclgvNm'],i['pblibId'])==(r['시도지자체'],r['pblibId']))) for r in hol}))
# 22시 이상 폐관
summ('폐관>=22:00 관 판A',[r for r in V if r['평일폐관']>='220000' and re.fullmatch(r'\d{6}',r['평일폐관'])])
summ('폐관>=22:00 관 판B',[r for r in V if r['평일폐관']>='220000' and re.fullmatch(r'\d{6}',r['평일폐관']) and r['use']>0])
# 부천
bc=[r for r in V if '부천' in r['시도지자체']]
print('부천 방'); [print('  ',r['관'],r['방'],r['종류'],r['use'],'/',r['tseat'],r['평일개관'],r['평일폐관'],r['운영판정']) for r in bc]
summ('부천',bc)
# 지자체별
reg=C.defaultdict(lambda:[0,0,0])
for r in V: reg[r['시도지자체']][0]+=r['use']; reg[r['시도지자체']][1]+=r['tseat']; reg[r['시도지자체']][2]+=1
print('지자체 수',len(reg))
for k,(u,t,m) in sorted(reg.items(),key=lambda a:-a[1][0]/a[1][1]): print(f'  {k} 방{m} {u}/{t} {u/t:.3f}')
with open(OUT,'w',encoding='utf-8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print('명단',OUT)
