#!/usr/bin/env python3
"""P080 덧점검(정의 글 10절, 본 계산을 본 뒤에 더함): (가) 칸마다 매끈한 선과 견준 넘침·모자람 (나) 건물면적 칸과 지자체 목록 '면적' 칸 맞대기
(다) 지자체 목록에서 문턱 둘레. 관 이름은 찍지 않는다."""
import contextlib, importlib.util, io, os, re, sys
import numpy as np, pandas as pd
여기 = os.path.dirname(os.path.abspath(__file__))
뿌리 = sys.argv[1] if len(sys.argv) > 1 else os.path.join(여기, '..', '..')
sys.argv = ['x', 뿌리]
sp = importlib.util.spec_from_file_location('본', os.path.join(여기, 'P080_문턱몰림_2021_연구원_P080.py'))
본 = importlib.util.module_from_spec(sp)
with contextlib.redirect_stdout(io.StringIO()):
    sp.loader.exec_module(본)
a = pd.to_numeric(본.정.BULD_AR, errors='coerce'); a = a[a > 0]
b = pd.to_numeric(본.정.BOOK_CO, errors='coerce'); b = b[b > 0]
print('(가) T, 아래 실제/선, 위 실제/선')
for x, w, 맞, Ts in ((a, 5, [(43, 500), (53, 500)], [33, 49, 66, 82, 99, 132, 165]), (b, 500, [(1500, 30000), (2500, 30000)], [1000, 2000, 3000, 4000, 5000])):
    for lo, hi in 맞:
        for T in Ts:
            p, q, *_ = 본.선(x, lo, hi, T, w); n, m = 본.셈(x, T, w)
            print(lo, T, f'{n}/{p:.1f}={n / p:.2f}', f'{m}/{q:.1f}={m / q:.2f}')

목록 = {'15116763': '부산광역시|동래구', '15090273': '부산광역시|영도구', '15138303': '경상남도|통영시', '15129731': '경기도|가평군', '15137513': '경기도|용인시',
       '15062405': '대전광역시|', '15142656': '전남광주통합특별시|남구', '15119894': '경기도|화성시', '3044643': '경기도|파주시', '15074091': '경상남도|양산시',
       '15093866': '충청남도|계룡시', '15095054': '충청남도|'}
def 이름(s):
    t = re.sub(r'\(.*?\)|\s', '', s)
    return re.sub('(작은)?도서관$', '', t) or t
s = 본.정.copy(); s['면'] = pd.to_numeric(s.BULD_AR, errors='coerce'); s['k'] = s.LBRRY_NM.map(이름)
모두 = []; 장 = []; 짝 = []
print('(나) 목록, 줄, 면적 값, 28~33, 33~38, 딱33(33.0~33.1), 최소 | 이름 맞은 곳, 1㎡ 안 같음')
for pk, 곳 in 목록.items():
    d = pd.read_csv(os.path.join(뿌리, f'culture-files/data/{pk}/latest.csv.gz'), dtype=str, keep_default_na=False, encoding='utf-8-sig')
    칸 = [c for c in d if '면적' in c and '부지' not in c][0]
    v = pd.to_numeric(d[칸].str.replace(r'[^0-9.]', '', regex=True), errors='coerce')
    모두.append(v[v > 0].rename(pk))
    책 = [c for c in d if ('장서' in c or c in ('도서', '도서(권)') or '자료수(도서)' in c)]
    if 책: 장.append(pd.to_numeric(d[책[0]].str.replace(r'[^0-9.]', '', regex=True), errors='coerce'))
    nm = [c for c in d if c.replace(' ', '') in ('작은도서관명', '도서관명', '명칭')]
    말 = ''
    if nm:
        t = pd.DataFrame({'k': d[nm[0]].map(이름), 'v': v}).dropna().drop_duplicates('k', keep=False)
        g = s[s.곳.str.startswith(곳) & s.면.gt(0)].drop_duplicates('k', keep=False).merge(t, on='k')
        같 = (g.면 - g.v).abs() <= 1
        말 = f'{len(g)} {int(같.sum())}'
        짝.append((pk, len(g), int(같.sum()), int(((g.면 / g.v) > 1.5).sum()), int(((g.면 / g.v) < 1 / 1.5).sum())))
    print(pk, len(d), int((v > 0).sum()), *본.셈(v, 33, 5), int(v.between(33, 33.1).sum()), v[v > 0].min(), 책[:1], '|', 말)
z = pd.concat(모두); y = pd.concat(장)
print('(다) 합', len(z), '33 둘레', 본.셈(z, 33, 5), '33 아래 모두', int((z < 33).sum()), '거짓', {T: 본.셈(z, T, 5) for T in (49, 66, 82, 99, 132, 165)})
print('장서 합', int((y > 0).sum()), 본.셈(y, 1000, 500), '1000 아래', int(((y > 0) & (y < 1000)).sum()), {T: 본.셈(y, T, 500) for T in (2000, 3000, 5000)})
print('짝 합', [sum(p[i] for p in 짝) for i in (1, 2, 3, 4)], '(맞은 곳, 1㎡ 안, 표준이 1.5배 넘게 큼, 작음)')
