#!/usr/bin/env python3
"""결과물 초안의 수·어림말을 하나씩 lab/claims 의 주장 글과 맞댄다.
쓰는 법: python3 code/P069_인용표_2021_연구원_P069사.py <초안.md>  → 표준 출력에 표, 표준 오류에 셈.
맞댄 곳 = 주장 / 계산 칸(연구원·검증원). 기계가 못 맞춘 것은 아래 읽음(줄|값, 초안 v4 의 줄 번호)으로 채우고, 없으면 '어긋남?'."""
import re, sys, yaml
from pathlib import Path
R = Path(__file__).resolve().parents[1]
D = {c['id']: c for p in ('P023', 'P066', 'P069', 'P071', 'P075') for c in yaml.safe_load(open(R / f'lab/claims/{p}.yaml', encoding='utf-8'))}
ID = re.compile(r'C\d{3}-\d\d')
N1 = r'(?:한|두|세|네)'
EST = re.compile(r'(?:스물|열|셋|넷|다섯|여섯|여덟|서른)(?:에| 가운데| 줄 가운데) (?:하나|둘|셋|넷|여섯|일곱|아홉)(?:쯤)?(?:에서 여덟| 남짓| 넘게)?|두 배쯤에서 두 배 반쯤|한 배 반 안팎|절반(?: 아래|에 못 미치|은 넘|이 안 되)?|스물이 안 되')
SKIP = re.compile(r'^\d+\. |https?://\S+|제\d+(?:조|항|호|유형)(?:제\d+항)?|별표 \d+|\d절|v\d|100분의 7|7퍼센트')
NUM = re.compile(r'\d[\d,]*(?:\.\d+)?(?:%p|%|권|관|곳|줄|건|원|일|명|번|개)?')
YEAR = re.compile(r'(?:19|20)\d\d(?:-\d\d-\d\d|년대|년)?(?: ?\d+월)?')
hand = {}
def 읽음(ln, vals, why): hand.update({f'L{ln}|{v}': why for v in vals.split('/')})
src = '맞음(원천 칸 — 실적 해·공시 해)'; head = '맞음(제목·이음말 — 바로 아래 줄의 주장과 같은 값)'; non = '주장 아님(보고서·자료 칸 이름, 글에 그렇게 표시)'
읽음(33, '2023년/2024년', src); 읽음(34, '2022/2025년', src); 읽음(139, '2024/2025/2026', src)
읽음(48, '2023/2024년/1,253관', head); 읽음(73, '2023/2025년/0', head); 읽음(77, '2022/2023년', head); 읽음(91, '7%', head); 읽음(154, '64곳', head)
읽음(43, '다섯에 하나', '맞음(읽음 — 주장 "5분의 1이 안 된다")'); 읽음(63, '다섯에 넷 넘게', '맞음(읽음 — 주장 "5곳 중 4곳을 넘지만")')
읽음(65, '절반은 넘', '맞음(읽음 — 주장 "절반을 넘지만 모두는 아니다")')
for n in (78, 195): 읽음(n, '다섯에 둘쯤', '맞음(읽음 — 적은 관 "열에 여섯쯤"의 나머지, 메모 칸에도 있음)')
읽음(80, '열에 여섯쯤', '맞음(읽음 — 주장 글은 "셋에 둘쯤", 검증원 꼬리표대로 낮춤)')
읽음(132, '넷에 셋쯤', '맞음(읽음 — 76.1%)'); 읽음(167, '절반이 안 되', '맞음(읽음 — 주장 "0.5 미만")')
읽음(200, '2007/2010년/2011년/2012년', non); 읽음(202, '2012년/2025년', non)


def find(n, ids):
    v = re.escape(re.match(r'[\d,.]+', n)[0].rstrip(',.').replace(',', ''))
    for key, name in (('주장', '주장'), ('연구원_계산', '계산 칸'), ('검증원_계산', '계산 칸')):
        for i in ids:
            if re.search(r'(?<![\d.])' + v + r'(?!\d|\.\d)', str(D[i].get(key, '')).replace(',', '')): return i, name
    return None, None


rows, cnt, sec = [], {}, ''
for ln, l in enumerate(open(sys.argv[1], encoding='utf-8').read().split('\n## 7.')[0].split('\n'), 1):
    if l.startswith('#'): sec = l.lstrip('# ').split(' ')[0]; continue
    if l.startswith('>') and ln < 8 or not l.strip() or re.match(r'\|[-|]+$', l): continue
    l = re.sub(r'^\d+\. ', '', l)
    line_ids = list(dict.fromkeys(ID.findall(l)))
    for s in ([l] if l.startswith('|') else re.split(r'(?<=[.)\]*]) (?=[^(])', l)):
        ids = list(dict.fromkeys(ID.findall(s))) or line_ids
        body = SKIP.sub(' ', ID.sub(' ', s))
        for i in ids: assert D[i]['상태'] == '확인', (ln, i, D[i]['상태'])
        for n in [m[0] for m in EST.finditer(body)]:
            hit = next((i for i in ids if n.strip() in D[i]['주장']), None)
            rows.append((sec, ln, n, ids, hit, '주장' if hit else None))
        for n in YEAR.findall(body):
            i, w = find(re.match(r'\d+', n)[0], ids); rows.append((sec, ln, n, ids, i, w))
        for n in [m[0] for m in NUM.finditer(YEAR.sub(' ', body)) if re.search(r'\d', m[0])]:
            i, w = find(n, ids); rows.append((sec, ln, n.rstrip(','), ids, i, w))
print('| 절·줄 | 주장 번호 | 값 | 상태 | 맞댐 |\n|---|---|---|---|---|')
seen = set()
for sec, ln, n, ids, i, w in rows:
    if (ln, n) in seen: continue
    seen.add((ln, n)); h = hand.get(f'L{ln}|{n}')
    r = f'맞음({w})' if i else (h or '어긋남?')
    cnt[r.split('(')[0]] = cnt.get(r.split('(')[0], 0) + 1
    who = i or ('·'.join(ids) if ids else '—')
    print(f"| {sec} L{ln} | {who} | {n} | {'확인' if who != '—' else '—'} | {r} |")
    if not i and not h: print(f'L{ln}|{n}', ids, file=sys.stderr)
print(cnt, '부른 주장', len({i for l in open(sys.argv[1], encoding='utf-8').read().split(chr(10)+'## 7.')[0].split(chr(10))[7:] for i in ID.findall(l)}), file=sys.stderr)
