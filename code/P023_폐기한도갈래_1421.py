#!/usr/bin/env python3
"""P023 폐기·제적 한도의 갈래 — lab/board/P023/정의_1421.md 를 옮긴 것.
쓰는 법: python3 code/P023_폐기한도갈래_1421.py [자료 저장소 폴더] [--read] [--law]"""
import os, re, sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
LAWREAD = '--law' in sys.argv
import P023_폐기상한_1321 as L  # noqa: E402  분모·조·문장·한도 식은 그대로
OVER = re.compile(r'(?:초과(?!하지|되지|할\s*수\s*없)|넘(?!지|을\s*수\s*없)).{0,30}(?:수\s*있|가능)|그러하지\s*(?:아니|않)|적용하지\s*(?:아니|않)|예외|제외|포함하지\s*(?:아니|않)|경우\s*외에는')
DELIB = re.compile('심의|의결|자문|승인|위원회')
NEW = re.compile('수집|구입|수입|입수|증가|신규|확충'); STOCK = re.compile(r'장서|소장|보유|자료|도서(?!관)')
YEAR = re.compile(r'연간|년간|매년|매\s*년|해마다|당해|해당\s*연도|해당\s*년도|그\s*해|1년|회계연도|연도')

OVER2 = re.compile(OVER.pattern + r'|그러지\s*아니|그렇지\s*않|않을\s*수\s*있|그\s*이상으로|준용하여.{0,30}수\s*있')  # 값을 본 뒤 고침(정의 글 6절)
YEAR2 = re.compile(YEAR.pattern.replace('당해', r'당해(?!\s*도서관)'))


def caps(s):
    """한도 문장이면 [(값, 기준)], 아니면 []"""
    if not L.P.search(s): return []
    out = []; prev = 0
    for m in L.N.finditer(s):
        if L.H.search(s[m.end():m.end() + 40]):
            b = s[max(prev, m.start() - 40):m.start()]
            out.append((L.val(m), '그해 들인 책' if NEW.search(b) else '장서' if STOCK.search(b) else '안 적음'))
        prev = m.end()
    return out


def fixed(arts, V, gg):
    D, E, both, narrow, juny, year = set(), set(), set(), set(), set(), set()
    for k, kind, no, ti, ss, _ in arts:
        i = next(i for i, s in enumerate(ss) if caps(s)); year |= {k for s in ss if caps(s) and YEAR2.search(s)}
        for j in range(i, len(ss)):
            s = ss[j]
            if not OVER2.search(s): continue
            if re.search(r'각\s*호', s):
                for x in ss[j + 1:]:
                    if re.match(r'\s*[①-⑳]', x): break
                    s += x
            if DELIB.search(s):
                D.add(k)
                if re.search(r'제\d+호|천재', s): both.add(k)
                if '초과하여' in s: narrow.add(k)
                if '준용' in s and '초과하여' not in s: juny.add(k)
            else: E.add(k)
    both |= D & E; E -= D; no = set(V) - D - E
    print('[고친 식] 심의로 넘김', len(D), gg(D), f'{len(D)/len(V):.1%}', '| 그 밖의 예외만', len(E), gg(E), '| 넘김 글 없음', len(no), gg(no), '| 둘 다', len(both), '| 좁은 셈(초과하여)', len(narrow), gg(narrow), '| 준용', len(juny))
    print('[고친 식] 한 해라는 말 없음', len(set(V) - year), gg(set(V) - year))


def rest(den, V):
    A, B, G2 = set(), {}, set()
    for k, kind, nm, no, ti, bd in L.src_text():
        if k not in den: continue
        full = ti + ' ' + bd
        if not (L.P.search(full) and L.B.search(full)): continue
        for s in L.sent(bd):
            if L.GIVE.search(s) or L.GIVEW.search(s): G2.add(k)
            if (L.P.search(s) or L.P.search(ti)) and L.LAW.search(s):
                if '범위' in s: A.add(k)
                else: B.setdefault(k, []).append((kind, no, ti, s.strip()))
    A -= set(V); B = {k: v for k, v in B.items() if k not in V and k not in A}
    print('범위를 법에', len(A), '| 범위 조건을 뺄 때 늘어나는 곳', len(B), '| 나눠 줌 두 식의 합', len(G2))
    return B


def main():
    den, _ = L.Q.load(True); gg = lambda s: sum(k[0] == '경기도' for k in s)
    V = defaultdict(set); over = defaultdict(set); year = set(); arts = []; give = set()
    for k, kind, nm, no, ti, bd in L.src_text():
        if k not in den: continue
        full = ti + ' ' + bd
        if not (L.P.search(full) and L.B.search(full)): continue
        ss = L.sent(bd); c = [x for s in ss for x in caps(s)]
        give |= {k for s in ss if L.GIVE.search(s)}
        if not c: continue
        V[k] |= set(c); year |= {k for s in ss if caps(s) and YEAR.search(s)}
        o = [s for s in ss if OVER.search(s)]
        for s in o: over[k].add('심의' if DELIB.search(s) else '예외')
        arts.append((k, kind, no, ti, ss, o))
    for v in V.values():
        for x in [x for x in v if x[1] == '안 적음']:
            if any(y[0] == x[0] and y[1] != '안 적음' for y in v): v.discard(x)
    print('분모', len(den), gg(den), '| 한도', len(V), gg(V), '| 나눠 줌', len(give), gg(give), '| 한도 조', len(arts))
    print('값', Counter('·'.join(f'{x:g}' for x in sorted({a for a, _ in v})) for v in V.values()))
    print('값×기준', Counter(' + '.join(f'{b} {a:g}' for a, b in sorted(v)) for v in V.values()))
    d = {k for k in over if '심의' in over[k]}; e = set(over) - d
    print('심의로 넘김', len(d), gg(d), '| 그 밖의 예외만', len(e), gg(e), '| 둘 다', sum(len(v) == 2 for v in over.values()), '| 넘김 글 없음', len(set(V) - set(over)))
    print('한 해라는 말 없음', len(set(V) - year), gg(set(V) - year), Counter('·'.join(f'{x:g}' for x in sorted({a for a, _ in V[k]})) for k in set(V) - year))
    print('부천', V[('경기도', '부천시')], over.get(('경기도', '부천시')), ('경기도', '부천시') in year)
    fixed(arts, V, gg); B = rest(den, V)
    t = ['도서관자료의 폐기 및 제적의 범위는 연간 해당 도서관 전체 장서의 100분의 7을 초과할 수 없다.', '다만, 도서관운영위원회 등의 심의를 거쳐 결정한 경우에는 100분의 7을 초과할 수 있다.']
    print('시행령 시험', caps(t[0]), bool(YEAR.search(t[0])), bool(OVER.search(t[0])), bool(OVER.search(t[1]) and DELIB.search(t[1])))
    if '--law' in sys.argv or LAWREAD:
        for k, v in B.items(): print(k, v)
    if '--read' in sys.argv or L.READ:
        for i, (k, kind, no, ti, ss, o) in enumerate(arts):
            print(f'\n#{i} {k[0]} {k[1]} {kind} {no} {ti} {sorted(V[k])} 해={k in year}')
            for s in ss:
                if s in o or caps(s) or re.search('위원회|심의|다만|초과', s): print('  ', ('심' if DELIB.search(s) else '예') if s in o else '-', s.strip()[:420])


if __name__ == '__main__':
    main()
