#!/usr/bin/env python3
"""P041 셋째 바퀴: C032-06("평일 20시 넘어 엶" 931/1,450)을 열람실 시간 / 자료실 시간 / 가를 수 없음으로 가른다.

쓰는 법: python3 -I code/P041_C032-06_가르기.py <culture-standard/data/lbrry/latest.csv.gz> [명단 폴더=lab/board/P041]

입력(모두 이 저장소에 있는 앞 바퀴 명단 + 원천 하나):
  표준 = culture-standard data/lbrry/latest.csv.gz (공공누리 1유형, 수집 2026-12-20)
  Y 명단 = lab/board/P041/P041_맞대기_명단.csv (C041-05 느슨판 204줄, 열람실 통합자료 info_v2 와 붙인 결과)
  O 명단 = lab/board/P041/P041_조례_맞대기_명단.csv (C041-08, 조례에 자료실·열람실 시각을 따로 적은 33개 지자체 189관)

규칙(한 가지로):
 1) 모집단 = C032-06 그대로: LBRRY_SE=공공도서관, WEEKDAY_OPER_COLSE_HHMM 을 HH:MM 으로 읽어 > 20:00 (00:00·빈칸·읽기 실패 제외). 931곳이어야 함.
 2) 관 열쇠 = (시도, LBRRY_NM, 평일 '개관-폐관'). 시도는 전라남도·광주광역시를 전남광주통합특별시와 같다고 봄.
    후보가 여럿이면 표준 SIGNGU_NM 이 명단 '시군구' 글자 안에 드는 줄만 남기고, 남은 줄 모두에 같은 증거를 붙인다
    (표준에는 같은 관이 두 줄 든 곳이 있다 — 인천 서구/서해구 개편 등. 남은 줄이 0이면 못 붙음).
 3) Y(열람실 통합자료 증거): Y 명단에 붙은 관에서 열람실자료 평일 폐관(HHMM, 240000=24:00)이 표준 폐관과 같으면 Y=같음, 다르면 Y=다름.
 4) O(조례 증거): O 명단 판정이 '열람실과 같음'·'폐관만 열람실' → O=열람실, '자료실과 같음'·'폐관만 자료실' → O=자료실,
    단 표준 폐관이 조례 자료실 폐관 중 하나와도, 열람실 폐관 중 하나와도 같으면 O=둘다(못 가름). '둘 다 아님'·'모름' → O=없음.
    순천시(관 하나 조례가 시 전체에 붙은 곳, C041-08 함정)는 O=없음으로 둔다.
 5) 갈래: ② 자료실 = O=자료실 이고 Y≠같음 / ① 열람실 = (O=열람실 또는 Y=같음) 이고 O≠자료실 / ③ 가를 수 없음 = 맞댄 관 중 나머지(O·Y 충돌 포함).
    맞대지 못한 관(O·Y 둘 다 없음)은 '표본 밖'.
"""
import csv, gzip, sys, os, collections, re

STD = sys.argv[1]
DIR = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), '..', 'lab', 'board', 'P041')
SIDO = {'전라남도': '전남', '광주광역시': '전남', '전남광주통합특별시': '전남'}
sido = lambda s: SIDO.get(s.strip(), s.strip())


def hm(s):
    s = (s or '').strip()
    m = re.fullmatch(r'(\d{1,2}):(\d{2})', s)
    return int(m[1]) * 60 + int(m[2]) if m else None


std = list(csv.DictReader(gzip.open(STD, 'rt', encoding='utf-8-sig')))
pub = [r for r in std if r['LBRRY_SE'] == '공공도서관']
pop = []
for r in pub:
    c = hm(r['WEEKDAY_OPER_COLSE_HHMM'])
    if c is None or c == 0:
        continue
    if c > 20 * 60:
        pop.append(r)
n_den = sum(1 for r in pub if hm(r['WEEKDAY_OPER_COLSE_HHMM']) not in (None, 0))
key = lambda s, n, w: (sido(s), n.strip(), w.strip())
idx = collections.defaultdict(list)
for i, r in enumerate(pop):
    idx[key(r['CTPRVN_NM'], r['LBRRY_NM'], f"{r['WEEKDAY_OPER_OPEN_HHMM'].strip()}-{r['WEEKDAY_OPER_COLSE_HHMM'].strip()}")].append(i)

Y, O = {}, {}


def pick(hit, sgg):
    if len(hit) <= 1:
        return hit
    return [i for i in hit if pop[i]['SIGNGU_NM'].strip() and pop[i]['SIGNGU_NM'].strip() in sgg]


amb = collections.Counter()
for r in csv.DictReader(open(os.path.join(DIR, 'P041_맞대기_명단.csv'), encoding='utf-8-sig')):
    hit = pick(idx.get(key(r['시도'], r['표준_이름'], r['표준_평일']), []), r['시군구'])
    if not hit:
        amb['Y_0'] += 1
        continue
    amb['Y_줄' + str(len(hit))] += 1
    for i in hit:
      sc = hm(pop[i]['WEEKDAY_OPER_COLSE_HHMM'])
      e = r['열람실자료_평일'].split('-')[1]
      yc = int(e[:2]) * 60 + int(e[2:4]) if e[:4].isdigit() else None
      Y[i] = '같음' if yc == sc else '다름'
for r in csv.DictReader(open(os.path.join(DIR, 'P041_조례_맞대기_명단.csv'), encoding='utf-8-sig')):
    hit = pick(idx.get(key(r['시도'], r['표준_이름'], r['표준_평일']), []), r['시군구'])
    if not hit:
        amb['O_0'] += 1
        continue
    amb['O_줄' + str(len(hit))] += 1
    i = hit[0]
    sc = hm(pop[i]['WEEKDAY_OPER_COLSE_HHMM'])
    rc = {hm(x.split('-')[1]) for x in r['조례_자료실'].split(' / ') if '-' in x}
    yc = {hm(x.split('-')[1]) for x in r['조례_열람실'].split(' / ') if '-' in x}
    p = r['판정']
    if r['시군구'] == '순천시':
        o = '없음'
    elif sc in rc and sc in yc:
        o = '둘다'
    elif p in ('열람실과 같음', '폐관만 열람실'):
        o = '열람실'
    elif p in ('자료실과 같음', '폐관만 자료실'):
        o = '자료실'
    else:
        o = '없음'
    for i in hit:
        O[i] = o

cls = {}
for i in set(Y) | set(O):
    o, y = O.get(i), Y.get(i)
    if o == '자료실' and y != '같음':
        cls[i] = '②자료실'
    elif (o == '열람실' or y == '같음') and o != '자료실':
        cls[i] = '①열람실'
    else:
        cls[i] = '③못가름'

N = len(pop)
print(f'모집단(C032-06 재현): {N}/{n_den} = {N / n_den * 100:.1f}%')
print('열쇠 못 붙음:', dict(amb))
print(f'맞댄 관: {len(cls)} = {len(cls) / N * 100:.1f}% (Y {len(Y)}, O {len(O)}, 둘 다 {len(set(Y) & set(O))})')
c = collections.Counter(cls.values())
for k in sorted(c):
    print(f'  {k}: {c[k]} ({c[k] / len(cls) * 100:.1f}%)')
print('Y 갈래:', collections.Counter(Y.values()), ' O 갈래:', collections.Counter(O.values()))
both = set(Y) & set(O)
print('둘 다 있는 관 O×Y:', collections.Counter((O[i], Y[i]) for i in both))
# 치우침
sd_all = collections.Counter(sido(pop[i]['CTPRVN_NM']) for i in range(N))
sd_s = collections.Counter(sido(pop[i]['CTPRVN_NM']) for i in cls)
print('시도별 표본/모집단:', {k: f'{sd_s[k]}/{sd_all[k]}' for k in sorted(sd_all, key=lambda k: -sd_all[k])})
gc = lambda i: hm(pop[i]['WEEKDAY_OPER_COLSE_HHMM'])
for nm, S in (('모집단', range(N)), ('표본', cls)):
    cc = collections.Counter('22시 이후' if gc(i) >= 22 * 60 else ('21시대' if gc(i) >= 21 * 60 else '20시대') for i in S)
    print(nm, '폐관 분포:', dict(cc))
for k in ('②자료실', '③못가름'):
    print(k, sorted(f"{pop[i]['CTPRVN_NM'][:2]} {pop[i]['SIGNGU_NM']} {pop[i]['LBRRY_NM']} {pop[i]['WEEKDAY_OPER_OPEN_HHMM']}-{pop[i]['WEEKDAY_OPER_COLSE_HHMM']} O={O.get(i)} Y={Y.get(i)}" for i in cls if cls[i] == k))

# 표준 안 겹친 줄(같은 관 두 줄 추정): 시도·이름·평일이 같고 도로명주소에서 괄호·공백·시군구 낱말을 지운 끝이 같음
def adr(r):
    a = re.sub(r'\(.*?\)|\s', '', r['RDNMADR'])
    return a.replace(r['SIGNGU_NM'].strip(), '').replace('서해구', '').replace('서구', '')[-14:]
dk = collections.Counter((sido(r['CTPRVN_NM']), r['LBRRY_NM'].strip(), r['WEEKDAY_OPER_OPEN_HHMM'], adr(r)) for r in pop)
print('모집단 안 겹친 줄(추정):', sum(v - 1 for v in dk.values() if v > 1))
# 덧: ① 안에서 개관까지 같은 줄(온전히 열람실 시간) / 폐관만 같은 줄(자료실 개관 + 열람실 폐관 같은 섞인 꼴)
full = set()
for r in csv.DictReader(open(os.path.join(DIR, 'P041_조례_맞대기_명단.csv'), encoding='utf-8-sig')):
    if r['판정'] == '열람실과 같음':
        full |= set(pick(idx.get(key(r['시도'], r['표준_이름'], r['표준_평일']), []), r['시군구']))
for r in csv.DictReader(open(os.path.join(DIR, 'P041_맞대기_명단.csv'), encoding='utf-8-sig')):
    if r['판정_0분'] == '같음':
        full |= set(pick(idx.get(key(r['시도'], r['표준_이름'], r['표준_평일']), []), r['시군구']))
one = [i for i in cls if cls[i] == '①열람실']
print('① 중 개관·폐관 모두 같음:', sum(i in full for i in one), '/ 폐관만 같음:', sum(i not in full for i in one))
# 민감도(본 값 아님): 23:59 를 24:00 으로 보면 ③ 중 조례 열람실 폐관 24:00 인 곳이 ① 로 옮겨질 수 있음 — 줄 수만 셈
print('③ 중 표준 폐관 23:59:', sum(1 for i in cls if cls[i] == '③못가름' and pop[i]['WEEKDAY_OPER_COLSE_HHMM'].strip() == '23:59'))
