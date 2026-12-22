# 검증원 5번 (2026-12-22 09:21) — C050-05·06·07 을 주장 문장과 원천만 보고 다시 센다. 파이썬 표준 라이브러리만.
# 내 읽기: 시각 = '숫자+시' 또는 '숫자:숫자'. 범위 = X요일(부터|에서|~|-|내지)Y요일(까지). 조 머리는 줄 앞 '#' 있어도 없어도.
import csv,re,os,sys
from collections import Counter,defaultdict
B='/home/claude/gov-lib-data/data/ordinance/'
BAD='작은 장난감 사립 기증 위탁 이동 학교 점자 장애 사용료 수수료 대출 명예 재활용 사람책 일부개정조례'.split()
TK='명칭 위치 휴관 개관 대출 이용 열람 기능 업무 설치 직무 사무 관장'.split()
R=list(csv.DictReader(open(B+'index.csv',encoding='utf-8-sig')))
def sido(s): return '전남광주통합특별시' if s in('전라남도','광주광역시') else s
def ok(r):
    n=re.sub(r'\s','',r['자치법규명'])
    return not r['기초'].startswith('_') and '도서관' in n and not any(b in n for b in BAD)
def arts(p):
    t=open(B+'text/'+p+'.md',encoding='utf-8').read()
    t=re.sub(r'\A---\n.*?\n---\n','',t,flags=re.S)
    m=re.search(r'^#*[ \t]*부[ \t]*칙.*$',t,flags=re.M)
    if m: t=t[:m.start()]
    A=[];cur=None
    for l in t.split('\n'):
        h=re.match(r'\s*#*\s*제\s*\d+\s*조(?:의\s*\d+)?\s*\(([^)]*)\)(.*)$',l)
        if h: cur=[h.group(1),[h.group(2)]];A.append(cur)
        elif cur: cur[1].append(l)
    return A
def clean(s): return re.sub(r'<[^<>]*>|\[[^\[\]]*\]|＜[^＜＞]*＞|〈[^〈〉]*〉','',s)
TIME=re.compile(r'\d\s*시|\d\s*[:：]\s*\d')
W='[월화수목금토일]'
def strip_(l):
    l=re.sub(W+r'요일\s*(?:부터|에서|~|∼|～|-|–|내지)\s*'+W+r'요일(?:\s*까지)?','',l)
    l=re.sub(r'토(?:요일)?\s*[·ㆍ・,･‧]?\s*(?:및|과|와)?\s*일요일[을은]?\s*제외','',l)
    l=re.sub(W+r'요일[과이]?[^.]{0,30}?(?:겹치|겹칠|중복)','',l)
    return l
def yoil(A):
    out=[]
    for ti,L in A:
        L=clean('\n'.join(L)).split('\n')
        if '휴관' not in ti and not any('휴관' in l for l in L): continue
        for l in L:
            s=strip_(l);t=TIME.search(l)
            if re.search('[월화수목금]요일',s) and (not t or '휴관' in l): out.append((ti,l.strip()))
            elif '휴관' in ti and not t and re.search(r'(?:매주|매월|매달|격주|째|번|정기휴관).{0,30}?'+W+'요일',s): out.append((ti,l.strip()))
    return out
def hlines(A):
    o=[]
    for ti,L in A:
        for l in clean('\n'.join(L)).split('\n'):
            if l.strip() and ('휴관' in l or '휴관' in ti): o.append(l)
    return o
def cls(A):
    if yoil(A): return '가'
    H=hlines(A)
    if any('별표' in l for l in H): return '가2'
    if any(re.search(r'규칙(?:으로|에서|에)\s*(?:따로|별도로)?\s*정',l) for l in H): return '나'
    for l in H:
        if '임시' in l: continue
        s=re.sub('조정할|한정하','',l)
        if re.search(r'(?:시장|군수|구청장|관장|소장).{0,25}?(?:정하|정한|정할|지정|결정|고시)',s) or re.search(r'규정으로\s*정',s): return '다'
    if any('휴관' in ti or '휴관' in clean('\n'.join(L)) for ti,L in A): return '라1'
    return '라2'
J=defaultdict(list);G=defaultdict(list);raw=set()
for r in R:
    if not ok(r): continue
    k=(sido(r['광역']),r['기초'])
    if r['광역']=='인천광역시' and r['기초'] in('중구','동구'): continue
    (J if r['종류']=='조례' else G)[k]+=arts(r['경로'])
S={k:A for k,A in J.items() if any(any(w in ti for w in TK) for ti,_ in A)}
C={k:cls(A) for k,A in S.items()}
if __name__=='__main__':
    print(len(J),len(S),Counter(C.values()));print('경기',Counter(v for k,v in C.items() if k[0]=='경기도'))
    print('부천',C[('경기도','부천시')],[k for k in C if C[k] in('다','가2')])
    # C050-07
    q=Counter()
    for k in S: q[C[k],('규칙없음' if k not in G else '규칙요일' if yoil(G[k]) else '규칙에요일없음')]+=1
    print(q,'계',sum(v for (c,s),v in q.items() if c!='가' and s=='규칙요일'))
    # C050-06
    L=list(csv.DictReader(open('/home/claude/lib-innovator/lab/board/P050/P050_규칙D_월요일전관휴관_층.csv',encoding='utf-8-sig')))
    print(len(L))
    for r in L:
        k=(sido(r['시도']),r['시군구'].replace(' ',''))
        print(k,C.get(k,'표본없음'),[re.findall('[월화수목금토일]요일',x[1]) for x in yoil(S.get(k,[]))],'| 규칙',([re.findall('[월화수목금토일]요일',x[1]) for x in yoil(G[k])] if k in G else '없음'))
