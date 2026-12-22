#!/usr/bin/env python3
"""P064 — C064-06 첫 문장 고침(→ C064-07) 확인. 정의: lab/board/P064/둘째바퀴_정의_1321.md (새 정의 없음)
C064-02 의 견줌에 든 '밤 아님' 교육청 관이 몇이고 어느 갈래인지, 그 관들을 빼면 맞춘 차이가 어떻게 되는지.
쓰는 법: python3 code/P064_문장고침_1421.py [자료 폴더=/home/claude]   관 이름은 찍지 않는다."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.argv = sys.argv[:2]
__file__ = os.path.join(H, 'P064_둘째바퀴_1321.py')
exec(compile(open(__file__, encoding='utf-8').read(), __file__, 'exec'))   # 앞 값 전부를 다시 찍는다
print('[1421] 문장 고침')
E_ = [r for r in D if r not in M and not r['g']['가']]
print('  밤 아님 교육청', len(E_), dict(C(r['k'] for r in E_)), '· 그중 견준 두 구간', dict(C(r['k'] for r in E_ if band(r) in (1, 2))))
for lab, cut in (('뺀 관 없음', ()), ('정각 교육청', ('정각',)), ('갈래 없음 교육청', ('없음',)), ('둘 다', ('정각', '없음'))):
    show('밤 − 아님, ' + lab, diff([r for r in D if r in M or r['g']['가'] or r['k'] not in cut], lambda r: r['g']['가']))
