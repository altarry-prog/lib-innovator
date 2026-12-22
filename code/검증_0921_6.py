"""검증원 6 (2026-12-22 0921): C041-04, C042-01~04 를 주장 문장과 원천만 보고 새로 계산."""
import csv,gzip,re,statistics as st,collections as C
G='/home/claude/gov-lib-data/data/';S='/home/claude/culture-standard/data/'
rd=lambda p:list(csv.DictReader(open(p,encoding='utf-8-sig')))
print('## C041-04')
rr=[r for r in rd(G+'reading-rooms/list.csv') if r['sggNm']=='부천시']
std=list(csv.DictReader(gzip.open(S+'lbrry/latest.csv.gz','rt',encoding='utf-8-sig')))
for r in rr:
    m=[s for s in std if (s['CTPRVN_NM'],s['SIGNGU_NM'],s['LBRRY_NM'])==(r['ctpvNm'],r['sggNm'],r['pblibNm'])]
    print(r['pblibNm'],r['totCrtrYmd'],[r[k] for k in('wkdyOperBgngTm','wkdyOperEndTm','wkndOperBgngTm','wkndOperEndTm')],len(m),
     [[s[k] for k in('WEEKDAY_OPER_OPEN_HHMM','WEEKDAY_OPER_COLSE_HHMM','SAT_OPER_OPER_OPEN_HHMM','SAT_OPER_CLOSE_HHMM','REFERENCE_DATE','LBRRY_SE')] for s in m])
b=C.Counter((s['CTPRVN_NM'],s['SIGNGU_NM'],s['LBRRY_NM']) for s in std if '부천' in s['SIGNGU_NM']);print('부천 줄',sum(b.values()),'겹침',[k for k,v in b.items() if v>1])
print('## C042-01')
A=rd(G+'dg/15142580-4-rlt-rdrm-info-v2/list.csv');I=rd(G+'dg/15142580-2-info-v2/list.csv')
key=lambda r:(r['lclgvNm'],r['pblibId'])
print(len(A),len({r['lclgvNm'] for r in A}),len(I),len({r['lclgvNm'] for r in I}),'관정보 열쇠 겹침',len(I)-len({key(r) for r in I}))
T='202612012024';sc=[r for r in A if r['totDt'][:12]==T];old=[r for r in A if r['totDt'][:12]!=T]
print('장면',len(sc),len({key(r) for r in sc}),len({r['lclgvNm'] for r in sc}),sorted({r['totDt'][12:] for r in sc}))
print('옛',len(old),len({r['totDt'] for r in old}),len({r['totDt'][:12] for r in old}),sorted({r['totDt'] for r in old}))
print('방열쇠겹침',len(A)-len({(*key(r),r['rdrmId']) for r in A}),'옛 줄 중 장면 관',sum(key(r) in {key(x) for x in sc} for r in old))
inf={key(r):r for r in I};print('안 붙는 장면 줄',sum(key(r) not in inf for r in sc))
print('빈칸',sum(not r['tseatCnt'].strip() for r in sc),'0',sum(r['tseatCnt'].strip()=='0' for r in sc))
R=[dict(r,t=int(r['tseatCnt']),u=int(r['useSeatCnt'] or 0),m=int(r['rmndSeatCnt'] or 0),k=key(r)) for r in sc if r['tseatCnt'].strip() and int(r['tseatCnt'])>0]
print('분석',len(R),len({r['k'] for r in R}),len({r['lclgvNm'] for r in R}),'합 안 맞음',sum(r['t']!=r['u']+r['m'] for r in R),'use 빈칸',sum(not r['useSeatCnt'].strip() for r in R),'rmnd 빈칸',sum(not r['rmndSeatCnt'].strip() for r in R))
def w(x):
    u,t=sum(r['u'] for r in x),sum(r['t'] for r in x);return f"{u}/{t}={100*u/t:.1f}% n={len(x)} 관={len({r['k'] for r in x})}" if t else 'x'
def q(v):a=st.quantiles(v,n=4,method='inclusive');return ' '.join(f'{100*x:.1f}' for x in a)
def bylib(x):
    d=C.defaultdict(list)
    for r in x:d[r['k']].append(r)
    return d
def kind(r):
    s=r['rdrmNm']+r['rdrmTypeNm']
    return '노트북' if '노트북' in s else '기타' if re.search('DVD|검색|자료실|장애',s) else '일반'
print('## C042-02')
for nm,x in(('A',R),('B',[r for r in R if r['u']>0])):
    d=bylib(x);print(nm,w(x),'방 Q1/중앙/Q3',q([r['u']/r['t'] for r in x]),'관',q([sum(r['u'] for r in v)/sum(r['t'] for r in v) for v in d.values()]))
    for k in('일반','노트북','기타'):print('  ',k,w([r for r in x if kind(r)==k]))
d=bylib(R);z=[r for r in R if r['u']==0];zl={r['k'] for r in z};full=[k for k in zl if all(r['u']==0 for r in d[k])]
print('0석 방',len(z),'관',len(zl),'통째',len(full),'그 방',sum(len(d[k]) for k in full))
print('## C042-03')
def op(r):
    i=inf[r['k']];h=r['totDt'][8:14];return i['wkdyOperBgngTm']<=h<i['wkdyOperEndTm']
O=[r for r in R if op(r)];N=[r for r in R if not op(r)]
end=lambda x:C.Counter(inf[r['k']]['wkdyOperEndTm'] for r in x)
print('열',w(O),end(O),'0석',sum(r['u']==0 for r in O),w([r for r in O if r['u']]));print('닫',w(N),end(N),'이용있음',sum(r['u']>0 for r in N))
print('폐관22+와 같은집합',{id(r) for r in O}=={id(r) for r in R if inf[r['k']]['wkdyOperEndTm']>='220000'})
rx=re.compile(r'매주\s*화|(^|[^주])화요일|첫\s*째\s*주\s*화|1\s*주\s*화')
H=[r for r in R if rx.search(inf[r['k']]['clsrInfoExpln'])]
for k,v in bylib(H).items():print(k,v[0]['pblibNm'],len(v),[r['u'] for r in v],inf[k]['clsrInfoExpln'])
for k in d:
    c=inf[k]['clsrInfoExpln']
    if '화' in c and not rx.search(c):print('  화 있으나 안 걸림',k,c)
print('## C042-04')
P=[r for r in R if '부천' in r['lclgvNm']];print(w(P),'중앙',st.median(r['u']/r['t'] for r in P))
for k,v in bylib(P).items():print(v[0]['pblibNm'],w(v),inf[k]['wkdyOperBgngTm'],inf[k]['wkdyOperEndTm'])
g=C.defaultdict(list)
for r in R:g[r['lclgvNm']].append(r)
for i,(k,v) in enumerate(sorted(g.items(),key=lambda kv:-sum(r['u'] for r in kv[1])/sum(r['t'] for r in kv[1]))[:5],1):print(i,k,w(v),{inf[r['k']]['wkdyOperEndTm'] for r in v})
print(len(g))
