#!/usr/bin/env python3
"""대체됨·철회 주장을 실수 갈래로 센다 (M3, 2026-12-22 22:21).

갈래는 기계가 고른 것이 아니라 사람(연구원 M3)이 메모와 갈아 끼운 새 주장을 읽고
주장마다 '주된 까닭' 하나만 붙인 것이다(까닭이 둘이면 새 주장이 고친 것 쪽).
이 스크립트는 빠짐·겹침이 없는지 보고 갈래별 수만 찍는다. 주장 내용은 찍지 않는다.
--이력 을 붙이면 git 이력에서 한 번이라도 '불일치'였던 주장 수도 센다.
"""
import glob, re, subprocess, sys
from collections import Counter
import yaml

갈래 = {
 '정의 빠짐': 'C008-04 C010-12 C015-05 C017-10 C017-13 C017-21 C017-22 C023-01 C023-02 C023-05 C023-18 C023-20 '
            'C028-02 C034-02 C035-04 C035-13 C035-14 C038-09 C039-04 C039-05 C039-06 C041-02 C046-02 '
            'C046-13 C046-14 C046-15 C049-08 C050-02 C050-08 C058-02 C058-06 C073-10',
 '겹친 줄': 'C010-08 C010-09 C041-01 C041-03 C041-06 C041-08 C041-10 C041-11 C041-12 '
          'C044-02 C044-03 C044-05 C044-06 C044-07 C050-03 C069-08',
 '이름 잇기': 'C010-01 C010-02 C010-03 C035-07 C041-07 C041-14 C041-15 C049-11 C050-01',
 '센 단위': 'C003-02 C003-04 C003-05 C017-07 C017-18',
 '낱말 규칙': 'C023-03 C023-04 C023-14 C023-17 C050-07',
 '문장이 값보다 넓거나 틀림': 'C008-03 C017-15 C017-16 C023-30 C023-31 C023-32 C023-33 C028-06 C028-07 C028-10 C033-09 C035-03 '
               'C040-01 C049-17 C060-12 C064-06 C066-03 C069-14 C073-20',
 '난수·동률': 'C014-27 C014-28 C038-10 C038-11 C051-03 C051-05 C051-06 C060-06 C062-03',
 '반올림': 'C035-06 C038-12 C067-03',
 '사람이 읽은 판정': 'C028-03 C028-05 C028-08 C072-04',
 '실수 아님(겹친 주장 묶기)': 'C050-04 C050-09 C069-09',
}

def main():
    상태 = {}
    for f in sorted(glob.glob('lab/claims/*.yaml')):
        for c in yaml.safe_load(open(f, encoding='utf-8')):
            상태[c['id']] = str(c.get('상태'))
    대상 = {i: s[:3].strip() for i, s in 상태.items() if s.startswith(('대체됨', '철회'))}
    표 = Counter(); 어디 = {}
    for g, ids in 갈래.items():
        for i in ids.split():
            표[i] += 1; 어디[i] = g
    print('대상', len(대상), Counter(대상.values()))
    print('빠진 것', sorted(set(대상) - set(어디)), '/ 남는 것', sorted(set(어디) - set(대상)),
          '/ 두 번', [i for i, n in 표.items() if n > 1])
    for g in 갈래:
        ids = [i for i in 대상 if 어디.get(i) == g]
        print(g, '합', len(ids), '대체됨', sum(대상[i] == '대체됨' for i in ids),
              '철회', sum(대상[i] == '철회' for i in ids), '문제 수', len({i.split('-')[0] for i in ids}))
    if '--이력' in sys.argv:
        def git(*a): return subprocess.run(['git', *a], capture_output=True, text=True).stdout
        판들 = git('log', '--format=%h', '--', 'lab/claims').split(); 한번 = set()
        for r in 판들:
            cur = None
            for l in git('grep', '-hE', r'^\s*(- id:|상태:)', r, '--', 'lab/claims').splitlines():
                m = re.search(r'id: *(\S+)', l)
                if m: cur = m[1]
                elif '불일치' in l and cur: 한번.add(cur)
        print('claims 가 바뀐 커밋', len(판들), '/ 한 번이라도 불일치', len(한번),
              Counter(상태.get(i, '없음')[:3] for i in 한번))
        print(' 갈래별', Counter(어디.get(i, '확인으로 돌아옴') for i in 한번))

if __name__ == '__main__':
    main()
