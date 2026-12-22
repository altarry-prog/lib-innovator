"""검증원 3 (2026-12-22 12:21) — C023-27·28·29 를 주장 문장과 원천만으로 다시 셈. P035 는 검증_P035_1221_검증원3.py"""
import csv,re,sys
B='/home/claude/gov-lib-data/data/ordinance/'
R=list(csv.DictReader(open(B+'index.csv',encoding='utf-8-sig')))
def body(p):
    t=open(B+'text/'+p+'.md',encoding='utf-8-sig').read()
    t=re.sub(r'\A---\n.*?\n---[ \t]*\n','',t,flags=re.S)
    m=re.search(r'(?m)^## 부칙',t)
    return t[:m.start()] if m else t
JO=re.compile(r'(?m)^[#\s*]*(제\d+조(?:의\d+)?)\s*\(([^)\n]*)\)')
def jos(t):
    ms=list(JO.finditer(t)); return [(m[1],m[2],t[m.end():(ms[i+1].start() if i+1<len(ms) else len(t))]) for i,m in enumerate(ms)]
BAD='작은·장난감·사립·기증·위탁·이동·학교·점자·장애·사용료·수수료·대출·명예·재활용·사람책·일부개정조례'.split('·')
KEY='명칭·위치·휴관·개관·대출·이용·열람·기능·업무·설치·직무·사무·관장'.split('·')
S={}
for r in R:
    n=re.sub(r'\s','',r['자치법규명'])
    if r['종류']!='조례' or r['기초'].startswith('_') or '도서관' not in n or any(b in n for b in BAD): continue
    S.setdefault((r['광역'],r['기초']),[]).extend(jos(body(r['경로'])))
S={k:v for k,v in S.items() if any(any(w in t for w in KEY) for _,t,_ in v)}
def run(S,lab):
    P=re.compile(r'(개인|기관|단체|주민|신청자).{0,40}기증할\s*수\s*있다|무상으로\s*기증할\s*수\s*있다'); N=re.compile(r'누구나|하고자|하려는|도서관에\s*(자료를\s*)?기증')
    al,rc,gv,sd,up,tt=set(),set(),set(),set(),set(),set()
    for k,v in S.items():
        for no,t,b in v:
            if '상호대차' in re.sub(r'\s','',t+' '+b):
                sd.add(k)
                if re.search('업무|기능|직무|사무|사업|역할',t): up.add(k)
                if '상호대차' in re.sub(r'\s','',t): tt.add(k)
            if '기증' in t or '기부' in t:
                b=re.sub(r'\s+',' ',b); c=[len(b)]
                if '다.' in b:c.append(b.index('다.')+2)
                if '②' in b:c.append(b.index('②'))
                f=b[:min(c)]; al.add(k)
                (gv if P.search(f) and not N.search(f) else rc).add(k)
    g=lambda s:(len(s),sum(k[0]=='경기도' for k in s))
    print(lab,g(set(S)),'기증',g(al),'받는',g(rc),'주는',g(gv),'둘다',len(rc&gv),'주는만',sorted(gv-rc));print(' 주는',sorted(gv))
    print(' 상호대차',g(sd),'업무제목',g(up),'나머지',len(sd-up),'제목',len(tt)); return sd-up
run(S,'206판')
S4={k:v for k,v in S.items() if k not in(('인천광역시','중구'),('인천광역시','동구'))}
rest=run(S4,'204판')
for k in sorted(rest): print('  ',k,[(n,t) for n,t,b in S4[k] if '상호대차' in re.sub(r'\s','',t+b)])
print('부천 기증조',[(n,t) for n,t,b in S4[('경기도','부천시')] if '기증' in t or '기부' in t])
print('--- 28')
for r in R:
    if r['광역']=='경기도' and r['기초']=='부천시':
        hit='도서관' in r['자치법규명'] or '독서' in r['자치법규명']
        t=re.sub(r'\s','',body(r['경로'])) if hit else ''
        print(hit,r['종류'],r['자치법규명'],r['공포일자'],[t.count(w) for w in('상호대차','책이음','책바다')],len(t))
        if hit:
            for n,ti,b in jos(body(r['경로'])):
                if re.search('교환|이관|협력|연계|협약|상호|공동',ti+b): print('    >>',n,ti,'|',re.sub(r'\s+',' ',b)[:900])
# C023-27 끝 문장: '다.' 를 넣지 않고 그 앞에서 자르면 주는 조가 몇 곳인가
P=re.compile(r'(개인|기관|단체|주민|신청자).{0,40}기증할\s*수\s*있다|무상으로\s*기증할\s*수\s*있다');N=re.compile(r'누구나|하고자|하려는|도서관에\s*(자료를\s*)?기증')
z=set()
for k,v in S4.items():
    for n,t,b in v:
        if '기증' in t or '기부' in t:
            b=re.sub(r'\s+',' ',b);f=b[:min([len(b)]+[b.index(x) for x in('다.','②') if x in b])]
            if P.search(f) and not N.search(f):z.add(k)
print("'다.' 앞에서 자르면 주는 조",len(z))
