#!/usr/bin/env python3
"""P023(P068) 폐기·제적 상한 — lab/board/P023/폐기상한_정의_1321.md 를 옮긴 것.
쓰는 법: python3 code/P023_폐기상한_1321.py [자료 저장소 폴더] [--read]   (--read: 걸린 문장을 찍어 눈으로 읽음)
글자가 있고 없음만 본다. 이름 x 값 표는 만들지 않는다."""
import csv, os, re, sys
from collections import Counter, defaultdict
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
A = [a for a in sys.argv[1:] if not a.startswith('--')]; READ = '--read' in sys.argv
LAB = A[0] if A else os.path.join(HERE, '..', '..'); G = os.path.join(LAB, 'gov-lib-data')
sys.argv = [sys.argv[0], G, '.']
import P023_204판_0821 as Q  # noqa: E402  분모 204곳은 확인된 코드 그대로
M = Q.M
P = re.compile(r'폐기|제적(?!\s*(?:위원|인원|과반))'); B = re.compile(r'자료|장서|도서(?!관)')
N = re.compile(r'(?:100|１００|일?백)\s*분의\s*(\d+(?:\.\d+)?|[일이삼사오육칠팔구십]+)|(\d+(?:\.\d+)?)\s*(?:퍼센트|프로|%|％)')
H = re.compile('초과|넘|이내|이하|범위|한도|미만|까지')
WHY = re.compile(r'이용\s*가치|훼손|파손|오손|분실|망실|유실|오염|낡')
OUT = '(?:배부|제공|양여|분양|기증|배포|교부|양도|나누)'
GIVE = re.compile(r'(?:폐기|제적).{0,80}(?:무상|무료).{0,20}' + OUT); GIVEW = re.compile(r'(?:폐기|제적).{0,80}' + OUT)
LAW = re.compile(r'(?:(?<![가-힣])(?:법|영)|도서관법|시행령)(?![가-힣])[^.]{0,40}?(?:따른|따르|따라|준용|정하는)')  # 값을 본 뒤 더함(정의 글 7절)
HAN = dict(zip('일이삼사오육칠팔구십', range(1, 11)))
val = lambda m: float(HAN.get(m[1], m[1]) if m[1] else m[2])
clean = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]*>|\[[^\]]*\]', '', s)).strip()
hang = lambda s: [x for x in re.split(r'(?=[①-⑳])', s) if x.strip()]
sent = lambda s: [x for h in hang(s) for x in re.split(r'(?<=다\.)', h) if x.strip()]


def key(g, s): return (Q.GJ if g in ('전라남도', '광주광역시') else g, s)


def okname(n): n = n.replace(' ', ''); return '도서관' in n and not M.NAME_OUT.search(n)


def src_text():
    for r in csv.DictReader(open(G + '/data/ordinance/index.csv', encoding='utf-8-sig')):
        k = key(r['광역'], r['기초'])
        if r['기초'].startswith('_') or k in Q.GONE or r['종류'] not in ('조례', '규칙') or not okname(r['자치법규명']): continue
        t = M.strip_front(open(G + '/data/ordinance/text/' + r['경로'] + '.md', encoding='utf-8').read())
        for no, ti, bd in M.split_articles(t): yield k, r['종류'], r['자치법규명'], no, ti, clean(bd)


def src_csv():
    rows = list(csv.DictReader(open(G + '/data/collection_policy/ordinance_articles.csv', encoding='utf-8-sig')))
    print('맞대기 표 줄 수', len(rows))
    for r in rows:
        p = r['지자체'].split()
        if len(p) != 2 or r['종류'] not in ('조례', '규칙') or not okname(r['자치법규명']): continue
        k = key(*p)
        if k not in Q.GONE: yield k, r['종류'], r['자치법규명'], r['조'], r['조제목'], clean(r['본문'])


def judge(src, den):
    S = defaultdict(lambda: defaultdict(set)); hit = []
    for k, kind, nm, no, ti, bd in src:
        if k not in den: continue
        full = ti + ' ' + bd
        if not (P.search(full) and B.search(full)): continue
        S['폐기 조'][k].add(kind)
        if WHY.search(bd): S['사유'][k].add(kind)
        for s in sent(bd):
            if '범위' in s and (P.search(s) or P.search(ti)) and LAW.search(s): S['범위를 법에 맡김'][k].add(kind); hit.append(('법', k, kind, no, ti, s))
            if P.search(s):
                for m in N.finditer(s):
                    if H.search(s[m.end():m.end() + 40]):
                        S['좁은 값'][k].add(val(m)); S['좁은 곳'][k].add(kind); hit.append(('좁', k, kind, no, ti, s))
            if GIVE.search(s): S['나눠 줌'][k].add(kind); hit.append(('줌', k, kind, no, ti, s))
            if GIVEW.search(s): S['나눠 줌 넓은판'][k].add(kind)
        for h in hang(bd):
            if P.search(h) or P.search(ti):
                for m in N.finditer(h): S['넓은 값'][k].add(val(m)); S['넓은 곳'][k].add(kind); hit.append(('넓', k, kind, no, ti, h))
    return S, hit


def show(name, S, den):
    n = len(den); gg = lambda s: sum(k[0] == '경기도' for k in s); f = lambda s: f'{len(s)} ({len(s)/n:.1%}, 경기 {gg(s)})'
    lim = set(S['좁은 값']); why = set(S['사유']) - lim; word = set(S['폐기 조']) - lim - why
    print(f'== {name}: 분모 {n} (경기 {gg(den)})')
    print(' 폐기 조 있음', f(S['폐기 조']), '| 상한', f(lim), '| 사유만', f(why), '| 말만', f(word), '| 없음', f(set(den) - set(S['폐기 조'])))
    print(' 값(좁은판)', sorted(Counter('·'.join(f'{x:g}' for x in sorted(v)) for v in S['좁은 값'].values()).items()))
    print(' 넓은판', f(S['넓은 값']), sorted(Counter('·'.join(f'{x:g}' for x in sorted(v)) for v in S['넓은 값'].values()).items()))
    print(' 어디에', Counter('+'.join(sorted(v)) for v in S['좁은 곳'].values()))
    print(' 나눠 줌', f(S['나눠 줌']), Counter('+'.join(sorted(v)) for v in S['나눠 줌'].values()), '넓은판', f(S['나눠 줌 넓은판']))
    ref = set(S['범위를 법에 맡김']) - lim; print(' 상한 없는 곳 중 범위를 법·시행령에 맡김', f(ref), '사유만 가운데', len(ref & why), '말만 가운데', len(ref & word), '둘 다 아닌 나머지', len(set(den) - lim - ref), '| 상한도 있고 맡김도 있음', len(set(S['범위를 법에 맡김']) & lim))
    b = ('경기도', '부천시'); print(' 부천', {x: v.get(b) for x, v in S.items()})
    return lim


def main():
    den, _ = Q.load(True)
    law = re.sub(r'\s', '', open(G + '/data/law/도서관법 시행령/20261203_292191.md', encoding='utf-8').read())
    print('시행령 별표 7 글귀:', '전체장서의100분의7을초과할수없다' in law)
    T, hit = judge(src_text(), den); C, _ = judge(src_csv(), den)
    show('본계산', T, den); show('맞대기', C, den)
    for x in ('폐기 조', '좁은 값', '나눠 줌'):
        print('두 자료 차이', x, '본계산만', sorted(set(T[x]) - set(C[x])), '맞대기만', sorted(set(C[x]) - set(T[x])), '값 다름', [k for k in set(T[x]) & set(C[x]) if T[x][k] != C[x][k]])
    has = {k for k, kind, *_ in src_text() if kind == '규칙'} & set(den); print('읽은 규칙이 있는 곳', len(has), '없는 곳', len(den) - len(has))
    nar = {(h[1], h[3], h[2]) for h in hit if h[0] == '좁'}
    print('넓은판에만 있는 곳', len(set(T['넓은 값']) - set(T['좁은 값'])))
    if READ:
        for h in hit:
            if h[0] == '넓' and (h[1], h[3], h[2]) in nar: continue
            print(h[0], h[1][1], h[2], h[3], h[4], '|', h[5][:330])


if __name__ == '__main__':
    main()
