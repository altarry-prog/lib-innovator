#!/usr/bin/env python3
"""P041 (둘째 바퀴): 도서관 조례·시행규칙의 '자료실'·'열람실' 이용시간 조항 × 표준데이터 평일 운영 시간.

쓰는 법: python3 -I code/P041_조례_이용시간.py <gov-lib-data 경로> <culture-standard/data/lbrry/latest.csv.gz> [출력폴더]

원천: gov-lib-data data/ordinance/index.csv·text/ (국가법령정보센터 자치법규, 수집 2026-12-21, 저작권법 제7조 보호받지 않는 저작물)
      culture-standard data/lbrry/latest.csv.gz (전국도서관표준데이터, 공공누리 1유형, 수집 2026-12-20)

규칙(한 가지로만 읽히게):
 1) 대상 법규: index.csv 의 기초가 '_' 로 시작하지 않는 것(교육청·광역 본청 제외), 종류 조례·규칙 모두,
    자치법규명에 '도서관' 이 들고 EXCL(작은도서관·장난감·기증·이동·사립·위탁·제적·작은 등) 이 없는 것. 본문은 text/<경로>.md, 부칙 앞까지.
 2) 줄 단위. 한 줄에 '열람실' 이 있고 '자료실' 이 없으면 열람실 줄, '자료실' 이 있고 '열람실' 이 없으면 자료실 줄
    ('자료열람실'처럼 두 낱말이 다 든 줄, 둘 다 없는 줄은 버림). 줄이 (공백 뒤) 토요일·일요일·주말·공휴일로 시작하면 버림.
 3) 그 줄에서 첫 번째 시각 범위 하나만 뽑는다. 시각 꼴: 'HH:MM' 또는 '[오전|오후] N시[ M분]'.
    범위 = 시각, 그 뒤 12글자 안에 '~ ∼ ～ - 부터' 중 하나, 다시 그 뒤 시각. '오후 N시'(N<12) 는 N+12. 그 줄 첫 범위만 평일 값으로 본다.
    (별표·표(| 로 시작하는 줄)·'다음 각 호' 다음 줄에 방 이름 없이 시각만 있는 꼴은 뽑지 못한다 → 모름)
 4) 지자체(광역+기초)마다 자료실 시각 모음 R, 열람실 시각 모음 Y. '따로 적음' = R·Y 둘 다 있고 R 과 Y 가 겹치지 않음.
 5) 표준: 같은 시도(전라남도·광주광역시는 전남광주통합특별시도 같음)·SIGNGU_NM==기초, LBRRY_SE=공공도서관,
    OPER_INSTITUTION_NM 에 '교육' 이 없는 줄(교육청 관 제외). 평일 개관·폐관 'HH:MM', 00:00·빈칸은 모름.
 6) 관 판정(허용 0분): 열람실과 같음 = (개관,폐관) 이 Y 중 하나와 같음 / 자료실과 같음 = R 중 하나와 같음 /
    폐관만 열람실 = 폐관이 Y 의 폐관 중 하나와 같음(위 둘 아님) / 폐관만 자료실 = 같은 식으로 R / 둘 다 아님.
"""
import csv, gzip, re, sys, os, collections

GLD = sys.argv[1]
STD = sys.argv[2]
OUT = sys.argv[3] if len(sys.argv) > 3 else None
ORD = os.path.join(GLD, 'data', 'ordinance')
EXCL = re.compile(r'작은\s?도서관|장난감|기증|이동도서관|사립|위탁|제적|사람책|학교마을|청사도서관|상생|영어도서관|공용어|작은')
SIDO_EQ = {'전라남도': {'전라남도', '전남광주통합특별시'}, '광주광역시': {'광주광역시', '전남광주통합특별시'}}
T = r'(?:(오전|오후)\s*(\d{1,2})\s*시(?:\s*(\d{1,2})\s*분)?|(\d{1,2})\s*:\s*(\d{2}))'
RNG = re.compile(T + r'.{0,12}?(?:~|∼|～|-|부터)\s*' + T)


def tm(ap, h, m, hh, mm):
    if hh is not None:
        return int(hh) * 60 + int(mm)
    h = int(h)
    if ap == '오후' and h < 12:
        h += 12
    return h * 60 + int(m or 0)


def fmt(v):
    return f'{v // 60:02d}:{v % 60:02d}'


def extract(text):
    body = re.split(r'\n#+\s*부칙', text)[0]
    R, Y = set(), set()
    for line in body.split('\n'):
        s = line.strip()
        if not s or s.startswith('|') or re.match(r'^(토요일|일요일|주말|공휴일)', s):
            continue
        a, b = '자료실' in s, '열람실' in s
        if a == b:
            continue
        m = RNG.search(s)
        if not m:
            continue
        g = m.groups()
        rng = (tm(*g[0:5]), tm(*g[5:10]))
        if rng[1] <= rng[0]:
            continue
        (R if a else Y).add(rng)
    return R, Y


def t_std(s):
    m = re.fullmatch(r'(\d{1,2}):(\d{2})(?::\d{2})?', (s or '').strip())
    if not m:
        return None
    v = int(m.group(1)) * 60 + int(m.group(2))
    return None if v == 0 else v


def main():
    idx = list(csv.DictReader(open(os.path.join(ORD, 'index.csv'), encoding='utf-8-sig')))
    per = collections.defaultdict(lambda: {'R': set(), 'Y': set(), 'files': [], 'kinds': set(), 'timefiles': []})
    nfile = 0
    for r in idx:
        if r['기초'].startswith('_') or '도서관' not in r['자치법규명'] or EXCL.search(r['자치법규명']):
            continue
        p = os.path.join(ORD, 'text', r['경로'] + '.md')
        if not os.path.exists(p):
            continue
        nfile += 1
        R, Y = extract(open(p, encoding='utf-8').read())
        k = (r['광역'], r['기초'])
        d = per[k]
        d['files'].append(r['자치법규명'])
        if R or Y:
            d['timefiles'].append((r['종류'], r['자치법규명']))
            d['kinds'].add(r['종류'])
        d['R'] |= R
        d['Y'] |= Y
    n_sgg = len(per)
    anyt = [k for k, d in per.items() if d['R'] or d['Y']]
    both = [k for k, d in per.items() if d['R'] and d['Y'] and not (d['R'] & d['Y'])]
    onlyR = [k for k, d in per.items() if d['R'] and not d['Y']]
    onlyY = [k for k, d in per.items() if d['Y'] and not d['R']]
    print(f'대상 법규 {nfile}건, 지자체 {n_sgg}곳 | 자료실·열람실 시각을 하나라도 뽑은 곳 {len(anyt)} | 둘 다 따로 적음 {len(both)} | 자료실만 {len(onlyR)} | 열람실만 {len(onlyY)}')
    kinds = collections.Counter('+'.join(sorted(per[k]['kinds'])) for k in both)
    print('  따로 적은 곳의 출처 종류(조례/규칙):', dict(kinds))
    std = list(csv.DictReader(gzip.open(STD, 'rt', encoding='utf-8-sig')))
    rows, cnt, per_sgg = [], collections.Counter(), collections.Counter()
    for k in sorted(both):
        sd, sg = k
        d = per[k]
        libs = [s for s in std if (s['CTPRVN_NM'] == sd or s['CTPRVN_NM'] in SIDO_EQ.get(sd, set())) and s['SIGNGU_NM'] == sg
                and s['LBRRY_SE'] == '공공도서관' and '교육' not in s['OPER_INSTITUTION_NM']]
        if libs:
            per_sgg['표준에 관 있음'] += 1
        for s in libs:
            o, c = t_std(s['WEEKDAY_OPER_OPEN_HHMM']), t_std(s['WEEKDAY_OPER_COLSE_HHMM'])
            if o is None or c is None:
                v = '모름'
            elif (o, c) in d['Y']:
                v = '열람실과 같음'
            elif (o, c) in d['R']:
                v = '자료실과 같음'
            elif c in {y[1] for y in d['Y']}:
                v = '폐관만 열람실'
            elif c in {x[1] for x in d['R']}:
                v = '폐관만 자료실'
            else:
                v = '둘 다 아님'
            cnt[v] += 1
            rows.append(dict(시도=sd, 시군구=sg, 표준_이름=s['LBRRY_NM'], 표준_평일=f"{s['WEEKDAY_OPER_OPEN_HHMM']}-{s['WEEKDAY_OPER_COLSE_HHMM']}",
                             조례_자료실=' / '.join(f'{fmt(a)}-{fmt(b)}' for a, b in sorted(d['R'])),
                             조례_열람실=' / '.join(f'{fmt(a)}-{fmt(b)}' for a, b in sorted(d['Y'])),
                             판정=v, 시각_출처=' ; '.join(f'{a}:{b}' for a, b in d['timefiles']), 표준_기준일=s['REFERENCE_DATE']))
    print(f'따로 적은 {len(both)}곳 중 표준에 (교육청 아닌) 공공도서관이 있는 곳 {per_sgg["표준에 관 있음"]}, 관 {sum(cnt.values())}:', dict(cnt))
    bysgg = collections.defaultdict(collections.Counter)
    for r in rows:
        bysgg[(r['시도'], r['시군구'])][r['판정']] += 1
    dom = collections.Counter()
    for k, c in bysgg.items():
        dom[c.most_common(1)[0][0] if len(c) == 1 or c.most_common(2)[0][1] > c.most_common(2)[1][1] else '섞임'] += 1
    print('지자체 단위(가장 많은 판정, 동률이면 섞임):', dict(dom))
    for k in [('경기도', '부천시')]:
        d = per.get(k)
        print('\n[부천] 자료실', sorted(map(lambda x: (fmt(x[0]), fmt(x[1])), d['R'])), '열람실', sorted(map(lambda x: (fmt(x[0]), fmt(x[1])), d['Y'])), '출처', d['timefiles'])
        for r in rows:
            if r['시군구'] == '부천시':
                print('  ', r['표준_이름'], r['표준_평일'], r['판정'])
    if OUT:
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, 'P041_조례_맞대기_명단.csv'), 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        with open(os.path.join(OUT, 'P041_조례_시각_지자체.csv'), 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f)
            w.writerow(['시도', '시군구', '자료실', '열람실', '분류', '시각_출처'])
            for k, d in sorted(per.items()):
                cls = '따로 적음' if k in both else ('자료실만' if k in onlyR else ('열람실만' if k in onlyY else ('같은 시각' if d['R'] and d['Y'] else '못 뽑음')))
                w.writerow([k[0], k[1], ' / '.join(f'{fmt(a)}-{fmt(b)}' for a, b in sorted(d['R'])),
                            ' / '.join(f'{fmt(a)}-{fmt(b)}' for a, b in sorted(d['Y'])), cls, ' ; '.join(f'{a}:{b}' for a, b in d['timefiles'])])


if __name__ == '__main__':
    main()
