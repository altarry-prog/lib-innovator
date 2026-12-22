import csv,os,sys
R='/home/claude/gov-lib-data/data/ordinance/'
bad='작은도서관 학교도서관 위원회 기금 장애 점자 등록'.split()
rows=list(csv.DictReader(open(R+'index.csv',encoding='utf-8-sig')))
docs=[r for r in rows if r['기초'].strip() and not r['기초'].startswith('_') and '도서관' in r['자치법규명'] and not any(b in r['자치법규명'] for b in bad)]
raw={(r['광역'],r['기초']) for r in docs}
f=lambda g:'전남광주통합특별시' if g in('전라남도','광주광역시') else g
S={};miss=0
for r in docs:
    k=(f(r['광역']),r['기초']); p=R+'text/'+r['경로']+'.md'
    if not os.path.exists(p): miss+=1; t=''
    else: t=open(p,encoding='utf-8').read()
    S[k]=S.get(k,False) or '대출' in t
dup=sorted(k[1] for k in S if sum((g,k[1]) in raw for g in('전라남도','광주광역시','전남광주통합특별시'))>1)
print('문서',len(docs),'본문없음',miss,'이름짝',len(raw),'시군구',len(S),'대출',sum(S.values()),'부천뺌',sum(v for k,v in S.items() if k[1]!='부천시'),'겹침',dup)
print('대출 없는 곳',[k for k,v in S.items() if not v])
P='/home/claude/lib-innovator/출품/시연/도서관-규칙-답하기/시군구-명단.csv'
L=list(csv.DictReader(open(P,encoding='utf-8-sig'))); print('명단 줄',len(L),L[0])
c=list(L[0]); M={(r[c[0]],r['기초']):r for r in L}
print('차집합',set(S)-set(M),set(M)-set(S)); 
print('겹친 줄',len(L)-len(M),'대출 칸 어긋남',[k for k in S if k in M and (int(M[k]['대출이 든 볼 문서 수'])>0)!=S[k]],'문서 수 합',sum(int(r['볼 문서 수']) for r in L))
