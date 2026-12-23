#!/usr/bin/env python3
"""검증원-1 2026-12-23 10:21 — C114-04·05·06 을 주장 문장만 보고 다시 계산.
저장소 파일을 쓰지 않는다. 쓰는 법: python3 -I code/검증_1223_1021_1.py [인용을 적을 json 경로]"""
import csv, re, sys, json, hashlib, collections as C
B = '/home/claude/gov-lib-data/data/ordinance/'
HEAD = re.compile(r'^[#\s]*제\s*(\d+)\s*조(?:\s*의\s*(\d+))?\s*\(([^)\n]*)\)', re.M)
NUM = r'제\s*(\d+)\s*조(?:\s*의\s*(\d+))?'
FULL = re.compile(r'(?<![가-힣])「?\s*도서관법(\s*시행령)?\s*」?\s*(?:\([^)]{0,40}\))?\s*' + NUM)
DEF_L = re.compile(r'도서관법\s*」?\s*\(\s*이하\s*["“”\'‘’「]?\s*법\s*["“”\'‘’」]?\s*이라')
DEF_D = re.compile(r'도서관법\s*시행령\s*」?\s*\(\s*이하\s*["“”\'‘’「]?\s*(영|시행령)\s*["“”\'‘’」]?\s*이라')
SH_L = re.compile(r'(?<![가-힣「])(?<!같은 )(?<!같은)법\s*' + NUM)
SH_D = re.compile(r'(?<![가-힣「])(?<!법 )(?:영|시행령)\s*' + NUM)

def body(p):
    t = open(p, encoding='utf-8').read()
    t = re.sub(r'\A---\n.*?\n---\n', '', t, flags=re.S)
    m = re.search(r'^#+\s*부칙', t, re.M)
    return t[:m.start()] if m else t

def clean(s):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]*>|\[[^\]]*\]', '', s)).strip()

def jo(a, b): return a + ('의' + b if b else '')

def articles(t):
    ms = list(HEAD.finditer(t))
    for i, m in enumerate(ms):
        e = ms[i+1].start() if i+1 < len(ms) else len(t)
        yield jo(m[1], m[2]), m[3].strip(), clean(t[m.end():e])

def sentence(s, a, b):
    """인용이 든 문장: 마침('다.') 또는 동그라미 숫자에서 자름"""
    cuts = [0] + [x.end() if x.group() else x.start() for x in re.finditer(r'(?<=다\.)|(?=[①-⑳])', s)] + [len(s)]
    l = max(c for c in cuts if c <= a); r = min(c for c in cuts if c >= b)
    return s[l:r].strip()

def cites():
    rows = list(csv.DictReader(open(B + 'index.csv', encoding='utf-8-sig')))
    out = {}; 
    for r in rows:
        t = body(B + 'text/' + r['경로'] + '.md'); ct = clean(t)
        dl, dd = bool(DEF_L.search(ct)), bool(DEF_D.search(ct))
        for no, title, s in articles(t):
            hits = [(m, '영' if m[1] else '법', jo(m[2], m[3])) for m in FULL.finditer(s)]
            if dl: hits += [(m, '법', jo(m[1], m[2])) for m in SH_L.finditer(s)]
            if dd: hits += [(m, '영', jo(m[1], m[2])) for m in SH_D.finditer(s)]
            for m, k, n in sorted(hits, key=lambda x: x[0].start()):
                key = (r['원천주소'], no, k, n)
                d = out.setdefault(key, dict(url=r['원천주소'], 광역=r['광역'], 기초=r['기초'], 법규=r['자치법규명'],
                         시행=r['시행일자'], 조=no, 제목=title, 법영=k, 번호=n, 문장=[], 뒤=[]))
                d['문장'].append(sentence(s, m.start(), m.end())); d['뒤'].append(s[m.start():m.end()+90])
    return rows, list(out.values())

STRICT_L = re.compile(r'도서관법\s*」?\s*\(\s*이하\s*["“\'‘]\s*법\s*["”\'’]\s*이라')  # 뒤집힌 따옴표(”법“) 뺌
def has(*w): return lambda x: any(k in x for k in w)
RULE = {('법','2'): lambda x: True, ('법','31'): has('등록','폐관'), ('법','31의2'): lambda x: True,
 ('법','27'): lambda x: has('설립','설치','목적')(x) and '대표도서관' not in x, ('법','30'): has('위원회'),
 ('법','29'): lambda x: has('위탁','수탁')(x) and has('비용','경비')(x) and '지원' in x, ('법','33'): has('사용료'),
 ('법','9'): has('기증','기부'), ('법','5'): has('폐기','자료기준','자료 기준'), ('법','28'): has('업무를 수행할 수 없'),
 ('법','19'): has('조사'), ('법','8'): has('개인정보'), ('영','3'): lambda x: '인정받은' not in x,
 ('영','18'): has('등록','폐관'), ('영','5'): has('폐기'), ('영','12'): has('독서진흥','독서 진흥'),
 ('영','19'): has('복사','사용료'), ('영','21'): has('취약계층')}

def old(cs):
    o = []
    for c in cs:
        f = RULE.get((c['법영'], c['번호']))
        if f and f(c['제목'] + ' ' + ' '.join(c['문장'])): o.append(c)
    return o

def show(name, rows, cs):
    print('==', name); print('법규', len(rows), '인용', len(cs), '법규수', len({c['url'] for c in cs}), dict(C.Counter(c['법영'] for c in cs)))
    o = old(cs); late = [c for c in o if c['시행'] >= '2022-12-08']
    print('옛 번호', len(o), '법규', len({c['url'] for c in o}), '| 2022-12-08 이후', len(late), len({c['url'] for c in late}))
    print(C.Counter((c['법영'], c['번호']) for c in o).most_common()); print(C.Counter(c['광역'] for c in o).most_common())
    t2 = [c for c in o if (c['법영'], c['번호']) == ('법', '2')]
    print('제2조 가운데 제4·6호', sum(any(re.search(r'제2조\s*(제\d+항\s*)?제[46]호', x.replace('제 2조','제2조')) for x in c['뒤']) for c in t2))
    return o

if __name__ == '__main__':
    rows, cs = cites()
    show('뜻 그대로(따옴표 꼴 안 가림)', rows, cs)
    L0 = DEF_L; DEF_L = STRICT_L; show('뒤집힌 따옴표 정의 뺌', *cites()); DEF_L = L0
    for c in cs:
        c['key'] = hashlib.sha256(f"P114L-20261223|{c['url']}|제{c['조'].split('의')[0]}조{'의'+c['조'].split('의')[1] if '의' in c['조'] else ''}|{c['법영']}|{c['번호']}".encode()).hexdigest()
    cs.sort(key=lambda c: c['key'])
    if len(sys.argv) > 1: json.dump(cs, open(sys.argv[1], 'w'), ensure_ascii=False)
    # C114-06: 표본 120 (열쇠 작은 차례)과 검증원의 둘째 읽기로 쉬운 방법 채점
    OLD = set("R003 R009 R010 R018 R019 R021 R035 R037 R047 R049 R074 R098".split()); AMB = {'R032'}  # 정답 칸을 열기 전에 적은 답
    n = lambda s: s.replace('제', '').replace('조', '')
    A = {(r['원천주소'], n(r['조']), r['법영'], r['번호']): r['표본'] for r in csv.DictReader(open('/home/claude/lib-innovator/출품/시연/조례-속-법-조항/정답-1.csv', encoding='utf-8-sig'))}
    S = [(A.get((c['url'], c['조'], c['법영'], c['번호'])), c['시행'] < '2022-12-08') for c in cs[:120]]
    use = [(i, e, i in OLD) for i, e in S if i not in AMB]
    print('표본 겹침', sum(i is not None for i, _ in S), '채점', sum(e == g for _, e, g in use), '/', len(use),
          '놓침', sum(g and not e for _, e, g in use), '헛짚음', sum(e and not g for _, e, g in use), '모두 맞음', sum(not g for *_, g in use))
