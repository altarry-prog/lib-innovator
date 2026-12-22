# 검증원 4 독립 재계산: C028-11·C028-12
import csv,re
from collections import Counter
A='/home/claude/gov-lib-data/data/assembly/'; W='/home/claude/gov-lib-data/data/law/'
csv.field_size_limit(10**9)
rd=lambda p:list(csv.DictReader(open(p,encoding='utf-8-sig')))
al=rd(A+'culture_bills.csv'); B=[r for r in al if r['PROPOSE_DT']<='2026-12-20']
sl=rd(A+'summaries.csv'); S={r['BILL_NO']:r['SUMMARY'] for r in sl}
print('전체',len(al),'고유',len({r['BILL_NO'] for r in B}),'대상',len(B),Counter(r['AGE'] for r in B),'요약 고유',len(S),len(sl))
print('요약 있음',sum(bool(S.get(r['BILL_NO'],'').strip()) for r in B))
T=[r for r in B if re.search('^(도서관법|작은도서관 진흥법|독서문화진흥법) ',r['BILL_NAME'])]; X=[r for r in B if r not in T]
a=[r for r in X if '도서관' in r['BILL_NAME']]; b=[r for r in X if '도서관' not in r['BILL_NAME'] and '도서관' in S.get(r['BILL_NO'],'')]
print('세 법',len(T),'가',len(a),Counter(r['BILL_NAME'].split()[0] for r in a)); print('나',len(b))
for r in b: print('  ',r['AGE'],r['BILL_NO'],r['BILL_NAME'][:45],'|',r['PROC_RESULT'])
print(Counter(r['판정'] for r in B),Counter((r['판정'],r['COMMITTEE']) for r in B).most_common(6))
E_=[r for r in B if r['COMMITTEE']=='교육위원회']; print('교육위',len(E_),Counter(r['판정'] for r in E_),[(r['BILL_NO'],r['BILL_NAME'][:12]) for r in a if r in E_])
print([(r['BILL_NO'],r['COMMITTEE'],r['판정']) for r in a if r['BILL_NAME'].startswith('학교')])
print('--C028-12')
for n in('2220139','2224040'):
    r=[x for x in al if x['BILL_NO']==n]; t=re.sub(r'\s+',' ',S[n]); print(len(r),r[0]['BILL_NAME'],[r[0][k] for k in('PROPOSE_DT','CMT_PRESENT_DT','PROC_RESULT')])
    print({w:t.count(w) for w in('우선구매','인증','전자출판물은 제외','점검ㆍ공표','위임','분리하여 발주','대가 산정 기준을 고시','보고하도록')})
    print('  공공·학교도서관 글자',t.count('공공도서관'),t.count('학교도서관'))
d=open(W+'출판문화산업 진흥법/20251001_276403.md',encoding='utf-8').read()
i=re.search(r'(?m)^## *부칙',d); print('부칙',i and i[0]); body=d[:i.start()]; c=re.sub(r'\s','',body)
print({w:c.count(w) for w in('우선구매','협동조합','분리하여','발주','용역','인증')},[c[m.start()-60:m.end()+20] for m in re.finditer('인증',c)])
j=c.find('제7조의2'); 
for m in re.finditer('독려하여야한다',c): print(c[m.start()-160:m.end()])
print([r for r in rd(W+'history.csv') if r['법령명']=='출판문화산업 진흥법'])
