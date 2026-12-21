# 검증원 독립 계산: P023(C023-01~05), P017(C017-05·06). 연구원 코드는 보지 않고 새로 정의.
import os as _os  # 자료 저장소들이 있는 폴더: 환경변수 LAB_DATA, 없으면 이 저장소 옆(형제 폴더)
LAB_DATA = _os.environ.get('LAB_DATA') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..'))
import csv,re,collections,random,sys,os
B=_os.path.join(LAB_DATA, 'gov-lib-data/data/ordinance/')
R=list(csv.DictReader(open(B+'index.csv',encoding='utf-8-sig')))
EX='작은|장난감|사립|기증|위탁|이동|학교|병영|병원|꿈나무|어린이 ?도서관|어린이 영어|청소년 ?도서관|마을|공동체|문고|특화|농촌|아파트|민간|문화의집|지혜|평생교육|점자|장애|책놀이|스마트도서관|공동주택|사용료|제적|폐기|재활용|사서|협의회|교육청'
def core(x):
    n=x['자치법규명']
    return x['기초'][0]!='_' and x['종류']=='조례' and '도서관' in n and not re.search(EX,n) and re.search('설치|운영|관리|설립|독서',n)
def bund(x):  # 도서관 조례 + 독서문화진흥류
    n=x['자치법규명']
    return core(x) or (x['기초'][0]!='_' and x['종류']=='조례' and re.search('독서|책 ?문화',n) and not re.search('작은|학교|서점|북스타트|청소년|어린이|장애|사립',n))
def body(x):
    p=B+'text/'+x['경로']+'.md'
    t=open(p,encoding='utf-8').read()
    return t.split('\n---\n',2)[-1]
def articles(t):
    t=t.split('## 부칙')[0]
    parts=re.split(r'\n(?=#####\s*제)',t)
    out=[]
    for p in parts:
        m=re.match(r'#####\s*(제\S+?조(?:의\d+)?)\s*\(?([^)\n]*)\)?',p)
        if m: out.append((m.group(1),m.group(2),p))
    return out
KEY={
 '상호대차':r'상호\s?대차|책이음|책바다|상호\s?대출',
 '어린이청소년공간':r'(어린이|유아|영유아|아동|청소년)[^\n.。]{0,8}(자료실|열람실|공간|전용|코너|도서실)|(어린이|영유아|유아)실',
 '이용자참여':r'운영위원회|이용자\s?(의견|참여|모니터|협의)|독자\s?(의견|위원)|도서관\s?운영\s?자문',
 '디지털':r'전자\s?도서관|전자\s?책|전자\s?자료|디지털|온라인|정보화|전자\s?정보|e-?book|누리집|무인',
}
def mk(filt):
    g=collections.defaultdict(list)
    for x in R:
        if filt(x): g[(x['광역'],x['기초'])].append(x)
    return g
def feats(xs):
    ts=[body(x) for x in xs]; T='\n'.join(ts)
    f={k:bool(re.search(v,T)) for k,v in KEY.items()}
    arts=[a for t in ts for a in articles(t)]
    f['봉사_본문']='자원봉사' in T
    f['봉사_조제목']=any('자원봉사' in a[1] for a in arts)
    # 독서동아리: 시설명 '독서동아리실' 만 있는 경우는 엄격판에서 제외
    T2=re.sub(r'독서\s?동아리실','',T)
    f['동아리_본문']=bool(re.search(r'독서\s?동아리|독서회',T))
    f['동아리_엄격']=bool(re.search(r'독서\s?동아리|독서회',T2))
    return f
if __name__=='__main__':
    for nm,flt in(('core',core),('bundle',bund)):
        g=mk(flt); print('==',nm,len(g),'곳; 경기',sum(1 for k in g if k[0]=='경기도'),'; 시단위',sum(1 for k in g if k[1].endswith('시')),'; 부천' ,('경기도','부천시') in g)
        print(' 경기 시군 수(도서관 조례 보유)/31:', sum(1 for k in g if k[0]=='경기도'))
        F={k:feats(v) for k,v in g.items()}
        c=collections.Counter(); cg=collections.Counter()
        for k,f in F.items():
            for a,b in f.items():
                c[a]+=b
                if k[0]=='경기도': cg[a]+=b
        print(' 전국',dict(c)); print(' 경기',dict(cg))
        print(' 부천',F.get(('경기도','부천시')))
    # 부천 개별
    for x in R:
        if x['기초']=='부천시':
            print(x['자치법규명'],feats([x]))

# ---- 2차: 엄격·넓은 두 정의 (낱말 정의 차이를 보려고) ----
KEY2={
 '상호대차_엄격':r'상호\s?대차|책이음|책바다',
 '상호대차_넓음':r'상호\s?대차|책이음|책바다|상호\s?대출|상호\s?(협력|교류)|도서관\s?간[^\n.]{0,10}(대출|협력|교환)|타\s?도서관[^\n.]{0,10}(대출|자료)',
 '어린이공간_엄격':r'(어린이|유아|영유아|아동|청소년)(자료실|열람실|도서실|전용|공간|코너|문고)|(어린이|영유아|유아|청소년)\s(자료실|열람실|도서실|공간|코너)',
 '어린이공간_넓음':r'(어린이|유아|영유아|아동|청소년)\s?[^\n.。]{0,12}(자료실|열람실|도서실|공간|코너|도서관|프로그램|독서)',
 '참여_엄격':r'이용자\s?(의견|참여|모니터|협의|대표)|독자\s?(의견|위원)|이용자[^\n.]{0,10}(건의|의견)|모니터',
 '참여_넓음':r'이용자\s?(의견|참여|모니터|협의|대표)|독자\s?(의견|위원)|건의|모니터|운영위원회|독서회',
 '디지털_엄격':r'전자\s?도서관|전자\s?책|e-?book|디지털\s?(도서관|자료|콘텐츠)|온라인\s?(회원|서비스|열람|대출)|가상\s?도서관|스마트\s?도서관',
 '디지털_넓음':r'전자\s?도서관|전자\s?책|전자\s?자료|전자\s?정보|e-?book|디지털|온라인|정보화|누리집|정보통신|무인|비대면',
}
def feats2(xs):
    T='\n'.join(body(x) for x in xs)
    return {k:bool(re.search(v,T)) for k,v in KEY2.items()}
def run2():
    g=mk(core)
    F={k:feats2(v) for k,v in g.items()}
    c=collections.Counter()
    for f in F.values():
        for a,b in f.items(): c[a]+=b
    print('== 2차 (core 206곳)', dict(c)); print(' 부천 core:',F[('경기도','부천시')])
    # 부천 시립 조례+규칙+해밀 합쳐서
    bx=[x for x in R if x['기초']=='부천시' and ('시립도서관' in x['자치법규명'] or '해밀' in x['자치법규명'])]
    print(' 부천 시립조례+시행규칙+해밀:',feats2(bx))
if __name__=='__main__': run2()
