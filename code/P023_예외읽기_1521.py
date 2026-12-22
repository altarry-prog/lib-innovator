#!/usr/bin/env python3
"""P023 '그 밖의 예외만' 46곳이 무엇에 관한 예외인지 — lab/board/P023/정의_1521_P023.md 를 옮긴 것.
쓰는 법: python3 code/P023_예외읽기_1521.py [자료 저장소 폴더] [--read]"""
import os, re, sys
from collections import Counter, defaultdict
READ = '--read' in sys.argv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import P023_폐기한도갈래_1421 as G  # noqa: E402
L = G.L
ACC = re.compile('천재|지변|재해|재난|화재|수해|사고|불가항력|전쟁|도난')
HO = re.compile(r'(?:제(\d+)항\s*)?제(\d+)호')


def ho(par, n):
    """항의 글에서 n호의 글"""
    m = re.search(rf'(?<![\d.]){n}\.\s(.*?)(?=(?<![\d.]){n + 1}\.\s|$)', par)
    return m[1] if m else ''


def refs(s, bd):
    pars = L.hang(bd); mine = next((p for p in pars if s.strip()[:40] in p), bd); out = []; last = None
    for m in HO.finditer(s):
        last = m[1] or last
        if last: ps = [p for p in pars if p.strip()[:1] == chr(0x2460 + int(last) - 1)]
        else: ps = [mine, bd]
        out.append((m[0], next((h for h in (ho(p, int(m[2])) for p in ps) if h), '못 찾음')))
    return out


def main():
    den, _ = L.Q.load(True); D = set(); E = defaultdict(list); V = set(); gg = lambda s: sum(k[0] == '경기도' for k in s); two = []
    for k, kind, nm, no, ti, bd in L.src_text():
        if k not in den: continue
        full = ti + ' ' + bd
        if not (L.P.search(full) and L.B.search(full)): continue
        ss = L.sent(bd); i = next((i for i, s in enumerate(ss) if G.caps(s)), None)
        if i is None: continue
        V.add(k)
        two += [(k, kind, no, s) for s in ss if len({b for _, b in G.caps(s)}) > 1]
        for j in range(i, len(ss)):
            s = ss[j]
            if not G.OVER2.search(s): continue
            if re.search(r'각\s*호', s):
                for x in ss[j + 1:]:
                    if re.match(r'\s*[①-⑳]', x): break
                    s += x
            if G.DELIB.search(s): D.add(k)
            else: E[k].append((kind, no, s.strip(), refs(s, bd)))
    only = {k: v for k, v in E.items() if k not in D}
    acc = {k for k, v in only.items() if any(ACC.search(s + ' '.join(t for _, t in r)) for _, _, s, r in v)}
    print('한도', len(V), gg(V), '| 심의', len(D), gg(D), '| 예외만', len(only), gg(only), '| 없음', len(V - D - set(only)), gg(V - D - set(only)))
    print('예외만 가운데 재해·사고', len(acc), gg(acc), '| 그 밖', len(only) - len(acc), sorted(set(only) - acc))
    print('넘김 문장이 호를 부르는 곳', sum(any(r for *_, r in v) for v in only.values()), '| 호를 못 찾은 곳', [k for k, v in only.items() if any(t == '못 찾음' for *_, r in v for _, t in r)])
    if READ:
        for k, v in only.items():
            for kind, no, s, r in v: print('\n', '사고' if k in acc else '그밖', *k, kind, no, '|', s[:300], *[f'\n     → {a}: {t[:160]}' for a, t in r])
        print('\n== 장서와 들인 책을 함께 적은 곳')
        for t in two: print(*t)
        print('\n== 넘김 글 없음'); no9 = V - D - set(only)
        for k, kind, nm, no, ti, bd in L.src_text():
            if k in no9 and any(G.caps(s) for s in L.sent(bd)): print('\n', *k, kind, no, ti, bd[:900])


if __name__ == '__main__':
    main()
