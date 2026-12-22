"""검증원 6 (2026-12-22 12:21) — C042-05, C053-01·02·03. 주장 문장만 보고 새로 짬. 업체 칸(corpList)은 읽지 않음."""
import csv,gzip,io,re,sys
from collections import Counter
from datetime import date
csv.field_size_limit(10**9)
R='/home/claude/'; ws=lambda s:re.sub(r'\s','',s or '')
rd=lambda p:csv.DictReader(open(R+'gov-lib-data/data/'+p,encoding='utf-8-sig'))
# ---- C042-05
inf={(r['lclgvNm'],r['pblibId']):r for r in rd('dg/15142580-2-info-v2/list.csv')}
A=[r for r in rd('dg/15142580-4-rlt-rdrm-info-v2/list.csv') if r['totDt'][:12]=='202612012024' and float(r['tseatCnt'] or 0)>0]
L=list(csv.DictReader(io.TextIOWrapper(gzip.open(R+'culture-standard/data/lbrry/latest.csv.gz'),'utf-8-sig')))
h=[];nj=bad=0
for r in A:
    i=inf.get((r['lclgvNm'],r['pblibId']))
    if not i: nj+=1; continue
    o,c=i['wkdyOperBgngTm'].strip(),i['wkdyOperEndTm'].strip()
    if not(o.isdigit() and c.isdigit()): bad+=1; continue
    if not o<=r['totDt'][8:14]<c and float(r['useSeatCnt'] or 0)>0: h.append((r,i))
print('C042-05 방',len(A),'못 붙음',nj,'시각 아님',bad,'| 닫혔을 시각에 이용',len(h),'관',len({(r['lclgvNm'],r['pblibId']) for r,_ in h}))
for r,i in h:
    m=[l for l in L if l['CTPRVN_NM']==i['ctpvNm'] and ws(l['SIGNGU_NM'])==ws(i['sggNm']) and ws(l['LBRRY_NM'])==ws(i['pblibNm'])]
    print(' ',i['lclgvNm'],i['pblibNm'],r['totDt'],r['useSeatCnt'],'/',r['tseatCnt'],'관정보',i['wkdyOperEndTm'],i['totCrtrYmd'],'표준',[(l['REFERENCE_DATE'],l['WEEKDAY_OPER_COLSE_HHMM']) for l in m])
# ---- C053
rows=[];n=0
for y in [f'-{y}' for y in range(2016,2025)]+['']:
    for r in rd(f'g2b_culture/contract{y}.csv'):
        n+=1; d=(r['dminsttList'] or '').strip('[]').split('],[')[0].split('^'); r['dm']=d[2] if len(d)>2 else ''
        r.pop('corpList',None)
        if '도서관' in r['cntrctNm']+'|'+r['cntrctInsttNm']+'|'+r['dm']: rows.append(r)
n1=len(rows); best={}
for r in rows:
    q=re.search(r'ctrtNo=([^&]*)',r['cntrctDtlInfoUrl']); o=re.search(r'ctrtChgOrd=(\d+)',r['cntrctDtlInfoUrl'])
    k=q[1] if q else r['cntrctDtlInfoUrl']; r['v']=(int(o[1]) if o else -1,r['rgstDt'])
    if k not in best or r['v']>best[k]['v']: best[k]=r
n2=len(best); H=[]
for r in best.values():
    r['n']=ws(r['cntrctNm'])
    if re.search('야간|심야|개관시간|개관연장|연장개관|24시간|당직|숙직|무인경비',r['n']): H.append(r)
b={}
for r in H:
    k=(r['cntrctInsttNm'],r['n'],r['wbgnDate'])
    if k not in b or r['rgstDt']>b[k]['rgstDt']: b[k]=r
def cl(r):
    s=r['n']
    if re.search('학교|대학|캠퍼스|유치원|교육대',s+'|'+r['cntrctInsttNm']+'|'+r['dm']) or re.search('[가-힣](초|중|고|여중|여고)(도서관|본관|교)',s) or re.search('버스|공연장|산책|인문학|강사|공사|설계|감리|폐기물|실태조사|콜센터|당직실|주말|국립중앙도서관',s): return '딴일'
    if re.search('무인경비|기계경비|당직기계',s): return '기계'
    if re.search('야간개관|야간열람실|열람실야간|야간운영|개관시간|개관연장|연장개관',s): return '밤'
    if re.search('야간경비|야간인력경비|야간방호|야간당직|당직|숙직|야간.*경비',s): return '사람'
    return '못가름'
C=Counter(cl(r) for r in b.values()); print('C053-01',n,n1,n2,len(H),len(b),C,round(100*C['밤']/len(b),1))
N=[r for r in b.values() if cl(r)=='밤']
a=[r for r in N if not re.search('시설관리|청소',r['n'])]
def days(r):
    try: return (date.fromisoformat(r['thtmScmpltDate'])-date.fromisoformat(r['wbgnDate'])).days+1
    except ValueError: return None
z=[r for r in a if days(r) and 300<=days(r)<=400]
v=sorted(float(r['thtmCntrctAmt'])*365/days(r) for r in z)
def q(p):
    i=(len(v)-1)*p; f=int(i); return v[f]+(v[min(f+1,len(v)-1)]-v[f])*(i-f)
print('C053-02 밤',len(N),'시설·청소 뺌',len(N)-len(a),'기간 뺌',len(a)-len(z),'남음',len(z),Counter(re.search('순천|삼척|군산|장성|$',r['cntrctInsttNm']+r['n'])[0] or r['cntrctInsttNm'] for r in z),'경비 든 이름',sum('경비' in r['n'] for r in z))
print('  최소·Q1·중앙·Q3·최대',*[round(q(p)) for p in(0,.25,.5,.75,1)])
s=0;e=[]
for r in z:
    if r['wbgnDate'][:4]=='2026':
        m=re.search(r'외(\d+)개소',r['n']); g=int(m[1])+1 if m else 1; s+=g; e.append((r['n'],days(r),g,round(float(r['thtmCntrctAmt'])/g)))
print('C053-03',len(e),'계약',s,'관'); [print('  ',x) for x in sorted(e,key=lambda x:x[3])]
