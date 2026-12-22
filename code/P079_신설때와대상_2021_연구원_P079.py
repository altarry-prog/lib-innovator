#!/usr/bin/env python3
"""P079 둘째 바퀴: 달리 정한 글귀가 들어간 때(C079-04), 사서를 두는 글귀의 대상 다섯 칸 × 만든 곳(C079-05).
정의: lab/board/P079/정의_2021_연구원_P079.md (글귀 뽑기는 정의_1921 과 그 코드의 식을 그대로 불러 씀)
쓰는 법: python3 -I code/P079_신설때와대상_2021_연구원_P079.py <gov-lib-data 폴더(커밋 0d26e237)>"""
import contextlib, io, os, re, runpy, sys
from collections import Counter
앞 = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'P079_사서조항_1921_연구원_P079.py')
with contextlib.redirect_stdout(io.StringIO()):
    g = runpy.run_path(앞)
rows, 문서, 대표, 대상표, 몸 = (g[k] for k in ('rows', '문서', '대표', '대상표', '몸'))
R = {r['경로']: r for r in rows}
날 = r'(\d{4})\.\s*(\d{1,2})\.\s*(\d{1,2})'
줄표 = re.compile(r'<[^<>]*신설\s*' + 날); 조표 = re.compile(r'\[본조신설\s*<?\s*' + 날)
고침 = re.compile(r'<[^<>]*개정\s*\d{4}')
iso = lambda m: '%s-%02d-%02d' % (m[1], int(m[2]), int(m[3]))

def 조들(p):
    조, 줄 = '', []
    for l in 몸(p).split('\n'):
        if l.startswith('## 부칙'): break
        if l.startswith('#'):
            yield 조, 줄
            조, 줄 = l, []
        else: 줄.append(l.strip())
    yield 조, 줄

# 앞 주장 재현
assert len(rows) == 1191 and len(문서) == 33
assert Counter(대표.values()) == {'가_수': 9, '나_법': 13, '다_그밖': 3, '라_임의노력': 8}
assert Counter(대상표.values()) == {'공공': 19, '작은': 7, '학교': 7}
다 = [p for p, v in 문서.items() if any(x[2] for x in v)]
assert len(다) == 9
print('앞 값 재현: 1191 / 33 / 9·13·3·8 / 19·7·7 / 달리 9')

결과 = {}
for p in 다:
    모음 = []
    for x in 문서[p]:
        if not x[2]: continue
        for 조, 줄 in 조들(p):
            if x[4] not in 줄: continue
            m, n = 줄표.search(x[4]), 조표.search('\n'.join(줄))
            if m: t = (iso(m), '뒤에 넣음', '줄')
            elif n: t = (iso(n), '뒤에 넣음', '조')
            elif R[p]['제개정구분'] == '제정': t = (R[p]['공포일자'], '제정 때부터', '제정 판')
            else: t = ('9999', '모름', R[p]['제개정구분'])
            모음.append(t + (bool(고침.search(x[4])) or bool(re.search(r'<[^<>]*신설[^<>]*개정', x[4])),))
            break
    결과[p] = min(모음) + (any(t[3] for t in 모음),)
for p, t in sorted(결과.items(), key=lambda z: z[1]): print('  ', p.split('/')[-1], t)
print('C079-04 갈래', Counter(t[1] for t in 결과.values()), '| 해', Counter(t[0][:4] for t in 결과.values() if t[1] == '뒤에 넣음'),
      '| 그 뒤 줄이 고쳐짐', sum(t[4] for t in 결과.values() if t[1] == '뒤에 넣음'),
      '| 2022-12-08 앞', sum(t[0] < '2022-12-08' for t in 결과.values()))

def 다섯(p):
    이름 = R[p]['자치법규명']; 칸 = []
    for x in 문서[p]:
        if x[0] != 대표[p]: continue
        a = 이름 + ' ' + x[4]
        칸.append('학교' if '학교' in a else '작은' if '작은' in a else '이동' if '이동도서관' in a else
                 '공공' if re.search(r'공공도서관|대표도서관|[시군구도]립', a + ' ' + x[3]) else '그 밖')
    return Counter(칸).most_common(1)[0][0]
def 만든곳(r): return {'_본청': '시·도', '_교육청': '교육청'}.get(r['기초'], '시·군·구')
칸 = {p: 다섯(p) for p in 문서}
print('C079-05 대상', Counter(칸.values()))
print('만든 곳', Counter(만든곳(R[p]) for p in 문서), '분모', Counter(만든곳(r) for r in rows))
print('엇걸기', sorted(Counter((만든곳(R[p]), 칸[p]) for p in 문서).items()))
print('갈래×대상', sorted(Counter((대표[p], 칸[p]) for p in 문서).items()))
print('달리 정한 9건 만든 곳', Counter(만든곳(R[p]) for p in 다))
