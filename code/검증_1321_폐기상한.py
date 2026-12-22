#!/usr/bin/env python3
"""검증원-4 독립 재계산: C023-30·31·32. 쓰는 법: 검증_1321_폐기상한.py <gov-lib-data 경로> [표본(출력)]
이름은 화면에만 찍고 파일로 남기지 않는다."""
import csv, re, sys, random, collections, pathlib
csv.field_size_limit(10**9)
R = pathlib.Path(sys.argv[1]); MODE = sys.argv[2] if len(sys.argv) > 2 else ''
BAD = '작은 장난감 사립 기증 위탁 이동 학교 점자 장애 사용료 수수료 대출 명예 재활용 사람책 일부개정조례'.split()
TIT = '명칭 위치 휴관 개관 대출 이용 열람 기능 업무 설치 직무 사무 관장'.split()
P = re.compile(r'폐기|제적(?!\s*(?:위원|인원|과반))')
B = re.compile(r'자료|장서|도서(?!관)')
N = re.compile(r'(?:100|１００|일?백)\s*분의\s*(\d+(?:\.\d+)?|[일이삼사오육칠팔구십]+)|(\d+(?:\.\d+)?)\s*(?:퍼센트|프로|%|％)')
H = re.compile(r'초과|넘|이내|이하|범위|한도|미만|까지')
WHY = re.compile(r'이용\s*가치|훼손|파손|오손|분실|망실|유실|오염|낡')
LAW = re.compile(r'(?:(?<![가-힣])(?:법|영)|도서관법|시행령)(?![가-힣])[^.]{0,40}?(?:따른|따르|따라|준용|정하는)')
G1 = re.compile(r'(?:폐기|제적).{0,80}(?:무상|무료).{0,20}(?:배부|제공|양여|분양|기증|배포|교부|양도|나누)')
G2 = re.compile(r'(?:폐기|제적).{0,80}(?:배부|제공|양여|분양|기증|배포|교부|양도|나누)')
ART = re.compile(r'^[#\s*]*(제\s*\d+\s*조(?:의\s*\d+)?)\s*\(([^)]*)\)', re.M)
def arts(path):
    t = path.read_text(encoding='utf-8-sig')
    if t.startswith('---'): t = t.split('\n---', 1)[1]
    t = re.split(r'^## 부칙', t, maxsplit=1, flags=re.M)[0]
    m = list(ART.finditer(t))
    for i, a in enumerate(m):
        b = t[a.end(): m[i+1].start() if i+1 < len(m) else len(t)]
        b = re.sub(r'\[[^\]]*\]', '', re.sub(r'<[^>]*>', '', b))
        yield a[1], a[2], re.sub(r'\s+', ' ', b).strip()
def sents(b): return [s for s in re.split(r'(?<=다\.)|(?=[①-⑳])', b) if s.strip()]
def paras(b): return [s for s in re.split(r'(?=[①-⑳])', b) if s.strip()]
rows = list(csv.DictReader(open(R/'data/ordinance/index.csv', encoding='utf-8-sig')))
docs = collections.defaultdict(list)
for r in rows:
    if r['기초'].startswith('_') or r['종류'] not in ('조례', '규칙'): continue
    n = re.sub(r'\s', '', r['자치법규명'])
    if '도서관' not in n or any(w in n for w in BAD): continue
    g = '전남광주통합특별시' if r['광역'] in ('전라남도', '광주광역시') else r['광역']
    if g == '인천광역시' and r['기초'] in ('중구', '동구'): continue
    docs[(g, r['기초'])].append((r['종류'], r['자치법규명'], list(arts(R/'data/ordinance/text'/(r['경로']+'.md')))))
D = sorted(k for k, v in docs.items() if any(d[0] == '조례' and any(any(w in t for w in TIT) for _, t, _ in d[2]) for d in v))
gg = lambda S: sum(k[0] == '경기도' for k in S)
def show(n, S): print(f'{n}: {len(S)} ({len(S)/len(D):.1%}) 경기 {gg(S)} 부천 {("경기도","부천시") in S}')
print('색인 줄', len(rows)); show('분모', D)
hit = collections.defaultdict(list); wide = set(); disc = collections.defaultdict(list)
law = set(); lawvar = collections.defaultdict(set); g1 = collections.defaultdict(set); g2 = set(); lawtxt = []
for k in D:
    for kind, name, A in docs[k]:
        for no, t, b in A:
            full = t+' '+b
            if not (P.search(full) and B.search(full)): continue
            disc[k].append((kind, name, no, t, b))
            for s in sents(b):
                if P.search(s):
                    for m in N.finditer(s):
                        if H.search(s[m.end():m.end()+40]): hit[k].append((kind, m[1] or m[2], name, no, t, s))
                pp = bool(P.search(s) or P.search(t))
                if '범위' in s and LAW.search(s):
                    if pp: law.add(k); lawtxt.append((k, no, t, s))
                    if P.search(s): lawvar['문장에만 P'].add(k)
                    lawvar['P 안 따짐'].add(k)
                if pp and LAW.search(s): lawvar["'범위' 안 따짐"].add(k)
                if G1.search(s): g1[k].add(kind)
                if G2.search(s): g2.add(k)
            for s in paras(b):
                if (P.search(s) or P.search(t)) and N.search(s): wide.add(k)
S = set(hit); no = [k for k in D if k not in S]
show('C30 상한', S)
print(collections.Counter(tuple(sorted({h[1] for h in hit[k]})) for k in S), '경기', collections.Counter(tuple(sorted({h[1] for h in hit[k]})) for k in S if k[0]=='경기도'))
print('곳:법규', collections.Counter(tuple(sorted({h[0] for h in hit[k]})) for k in S))
show('넓은판', wide); print('좁-넓', S-wide, '넓-좁', sorted(wide-S))
why = [k for k in no if any(WHY.search(b) for *_, b in disc[k])]
show('사유', why); show('폐기조만', [k for k in no if disc[k] and k not in why]); show('없음', [k for k in no if not disc[k]])
show('C31 법맡김', law-S); show('나머지', set(no)-law); show('상한+법', law & S)
for n, v in lawvar.items(): show('  달리 읽기 '+n, v-S)
show('C32 무상', g1); print(collections.Counter(tuple(sorted(v)) for v in g1.values())); show('무상 뺌', g2)
if MODE == '표본':
    L = sorted({(k, h[0], h[2], h[3], h[4], h[5]) for k in S for h in hit[k]})
    print('\n걸린 조문·문장', len(L))
    for i, x in enumerate(random.Random(2330).sample(L, 30)): print(f'[{i+1}]', x[0][1], x[1], x[3], x[4], '|', x[5][:420])
    print()
    for i, k in enumerate(random.Random(2331).sample(no, 20)):
        print(f'({i+1})', k[1], '법맡김' if k in law else '')
        for d in disc[k]: print('   -', d[0], d[2], d[3], '|', d[4][:700])
if MODE == '법': 
    for k, no_, t, s in lawtxt: print(k[1], '상한' if k in S else '', no_, t, '|', s[:300])
if MODE == '전체':
    for k in sorted(S):
        for h in hit[k]: print(k[1], h[1], h[3], h[4], '|', h[5][:260])
