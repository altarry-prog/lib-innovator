"""검증원 2321: C034-01~03 독립 재계산. 비공개 원천을 읽기만 하고 결론 숫자만 화면에 찍는다."""
import os as _os  # 자료 저장소들이 있는 폴더: 환경변수 LAB_DATA, 없으면 이 저장소 옆(형제 폴더)
LAB_DATA = _os.environ.get('LAB_DATA') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..'))
import json, glob, os
B = _os.path.join(LAB_DATA, 'gov-ax-lab/data/clean/d4l-local')
dirs = [B + '/2026-12-08'] + [d for d in sorted(glob.glob(B + '/2026-12-15-h34-*'))
                              if not d.endswith('해밀') and os.path.exists(d + '/trend-H.json')]
names = ['상동' if d.endswith('12-08') else d.split('h34-')[1] for d in dirs]
r1, r2, pos20 = [], [], {}
dz = {'Friday': [], 'Sunday': [], 'Monday': []}
for d, n in zip(dirs, names):
    H = {r['hour']: r['loan'] for r in json.load(open(d + '/trend-H.json'))['rows']}
    t = sum(H.values())
    r1.append((H.get('18', 0) + H.get('19', 0) + H.get('20', 0)) / t)
    r2.append(H.get('20', 0) / t)
    pos20[n] = H.get('20', 0) > 0
    D = {r['dayOfWeek']: r['loan'] for r in json.load(open(d + '/trend-D.json'))['rows']}
    for k in dz:
        if D.get(k, 0) == 0: dz[k].append(n)
print('관 수', len(dirs))
print('18~20 평균 %.2f%%, 20 평균 %.2f%%' % (100 * sum(r1) / len(r1), 100 * sum(r2) / len(r2)))
print('20칸>0 관 수', sum(pos20.values()))
print('20칸=0 관', [n for n, v in pos20.items() if not v])
for k, v in dz.items(): print(k, '0인 관', len(v), v)

# ---- C032-01: 자료실판(누리집 사본) vs 표준데이터판 ----
import csv, gzip
F = json.load(open(_os.path.join(LAB_DATA, 'bucheon-diorama/data/src/bcl/facilities.json')))
DAYS = ['월', '화', '수', '목', '금', '토', '일']
def closed_days(s):
    head = s.split('법정')[0]
    return {k for k in DAYS if k + '요일' in head}
def h(x): return int(x.split(':')[0]) + int(x.split(':')[1]) / 60
room = {}
for it in F['items']:
    o, c = it['hours']['종합자료실_평일'].split('~')
    room[it['library'].replace('도서관', '')] = (h(o), h(c), closed_days(it['closed']))
def open_at(tab, day, t): return sorted(n for n, (o, c, cd) in tab.items() if day not in cd and o <= t < c)
std = {}
for r in csv.DictReader(gzip.open(_os.path.join(LAB_DATA, 'culture-standard/data/lbrry/latest.csv.gz'), 'rt', encoding='utf-8-sig')):
    if r['SIGNGU_NM'] == '부천시' and r['LBRRY_SE'] == '공공도서관':
        cd = set()
        for p in r['CLOSE_DAY'].split('국가지정')[0].split('+'):
            p = p.strip()
            if p in DAYS: cd.add(p)
            elif p.endswith('요일') and p[0] in DAYS and len(p) == 3: cd.add(p[0])
        std[r['LBRRY_NM']] = (h(r['WEEKDAY_OPER_OPEN_HHMM']), h(r['WEEKDAY_OPER_COLSE_HHMM']), cd)
print('자료실판 관 수', len(room), '표준 부천 공공 줄 수', len(std))
for t in (20, 21):
    for day in ('월', '화', '금'):
        a, b = open_at(room, day, t), open_at(std, day, t)
        print(f'{day} {t}시 자료실판 {len(a)} {a} | 표준판 {len(b)}')
# 관 묶음(C034-02 용): 자료실 평일 21~22시 폐관, 자료실 18~19시 폐관, 표준 평일 20시 넘어 여는 관
late_room = sorted(n for n, (o, c, cd) in room.items() if c >= 21)
early_room = sorted(n for n, (o, c, cd) in room.items() if c <= 19)
print('자료실 21~22시 폐관', len(late_room), '18~19시 폐관', len(early_room))
def key(n): return n.replace('부천시립', '').replace('도서관', '').replace('부천', '').strip()
std_late = sorted(key(n) for n, (o, c, cd) in std.items() if c > 20)
print('표준 평일 20시 넘어 여는 관', len(std_late), std_late)
for lbl, grp in (('표준20넘', std_late), ('자료실21~22', late_room), ('자료실18~19', early_room)):
    g = [n for n in grp if n in pos20]
    print(lbl, '20칸>0', sum(pos20[n] for n in g), '/', len(g), '못 맞춘 이름', [n for n in grp if n not in pos20])
