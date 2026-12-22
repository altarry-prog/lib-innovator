#!/usr/bin/env python3
"""글이 부른 주장 번호마다 지금 claims 상태를 표로 낸다. 상태는 읽기만 한다.
쓰는 법: python3 code/정리_인용상태_1421.py [글 경로 ...]   (없으면 14:21 바퀴의 글 넷)
"C046-04·05" 처럼 이어 적은 번호와 "C054-01~06" 처럼 묶은 번호도 푼다. 본문 = 연구실 메모가 시작되기 앞까지, 메모 쪽은 따로 센다.
lab/results/ 의 글 본문에 `확인` 아닌 번호가 있으면 맨 위에 알리고 1 로 끝난다."""
import glob, os, re, sys, yaml
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = ['lab/results/P032/2026-12-22-평일밤-도서관-빈틈.md', 'lab/board/P046/결과물_초안_1421.md',
     'lab/board/P049/제안_한장_초안_1421.md', 'lab/board/P023/결과물_초안_v6_1421.md']
CUT = re.compile(r'^#+ (여기부터는 연구실 메모|results 로 올리기 전|올리기 전).*$', re.M)
def ids(t):
    o = set()
    for p, rest in re.findall(r'(C\d{3})-(\d{2}(?:\s?[·~]\s?\d{2}(?![\d.,%]))*)', t):
        k = re.split(r'\s?([·~])\s?', rest); a = int(k[0]); o.add(a_ := f'{p}-{a:02d}')
        for s, n in zip(k[1::2], k[2::2]):
            n = int(n); o |= {f'{p}-{x:02d}' for x in (range(a, n + 1) if s == '~' else [n])}; a = n
    return o
st = {}
for f in glob.glob(f'{R}/lab/claims/*.yaml'):
    for c in yaml.safe_load(open(f, encoding='utf-8')) or []: st[c['id']] = c['상태']
out, bad1 = [], []
for p in sys.argv[1:] or D:
    t = open(os.path.join(R, p), encoding='utf-8').read(); m = CUT.search(t)
    body, memo = (t[:m.start()], t[m.start():]) if m else (t, '')
    for name, part in (('본문', body), ('메모', memo)):
        by = {}
        for i in sorted(ids(part)): by.setdefault(st.get(i, '없는 번호'), []).append(i)
        if by: out.append((p, name, by))
        if name == '본문' and 'lab/results/' in p: bad1 += [f'{i}({s})' for s, l in by.items() if s != '확인' for i in l]
print('!!! 결과물에 `확인` 아닌 번호: ' + ', '.join(bad1) if bad1 else '결과물 본문의 번호는 모두 `확인`' if any('lab/results/' in p for p in (sys.argv[1:] or D)) else '(결과물 글은 넣지 않음)')
print('| 글 | 곳 | 상태 | 수 | 번호 |\n|---|---|---|---:|---|')
for p, n, by in out:
    for s, l in sorted(by.items()): print(f'| {os.path.basename(p)} | {n} | {s} | {len(l)} | {", ".join(l)} |')
sys.exit(bool(bad1))
