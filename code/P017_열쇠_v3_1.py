#!/usr/bin/env python3
"""P017 정답 열쇠 v3.1 만들기 (2026-12-22 03:21, 연구원-P017).

  python3 code/P017_열쇠_v3_1.py [<gov-lib-data 경로>] [<lib-innovator 경로>]

시험질문-v3.csv 는 고치지 않는다. 흠 후보 문항만 원천을 다시 열어 고친 뒤 시험질문-v3.1.csv 로 쓴다.
옛 값은 v3_정답판정·v3_정답경로·v3_정답값 칸에 그대로 남기고, 고침_갈래(열쇠가 틀림 / 질문이 두 가지로 읽힘 /
열쇠 맞음)와 고침_까닭 칸을 더한다. 숫자는 모두 이 스크립트가 원천에서 다시 센다(assert 로 확인).

정답값 칸 문법(v3.1 부터): ';' 로 자른 조각은 모두 있어야 맞음, '||' 는 '이것 아니면 저것'(두 읽기 모두 받음).
"""
import csv, json, os, sys
from collections import Counter, OrderedDict

G = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/gov-lib-data'
L = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/lib-innovator'
IN = os.path.join(L, 'lab/board/P017/시험질문-v3.csv')
OUT = os.path.join(L, 'lab/board/P017/시험질문-v3.1.csv')
D = lambda p: os.path.join(G, p)
rd = lambda p: list(csv.DictReader(open(D(p), encoding='utf-8-sig')))
meta = lambda f: json.load(open(D(f + '/meta.json'), encoding='utf-8'))

rows = OrderedDict((r['번호'], r) for r in csv.DictReader(open(IN, encoding='utf-8-sig')))
for r in rows.values():
    r['v3_정답판정'], r['v3_정답경로'], r['v3_정답값'] = r['정답판정'], r['정답경로'], r['정답값']
    r['고침_갈래'], r['고침_까닭'] = '', ''


def 고침(no, 고친갈래, 까닭, **kw):
    r = rows[no]
    for k, v in kw.items():
        r[k] = v
    r['고침_갈래'], r['고침_까닭'] = 고친갈래, 까닭


# --- V018: gg 학교도서관 STD_YY 뜻 -------------------------------------------------
gg = rd('data/gg/Schoollibrrydatahold/list.csv')
idx = {(x['INFO_PBLNTF_SCHOOL_CD'], x['STD_YY']): x for x in gg}
# STD_YY 와 학교알리미 폴더 연도(schoollib/<연도>)가 같은 뜻인지: 초등 학교마다 일반도서 수·공시 학생 수가 둘 다 같은지 센다
맞춤 = {}
for 연 in ('2024', '2025'):
    s = rd(f'data/schoollib/{연}/초등_자료보유.csv')
    for gy in ('2023', '2024', '2025'):
        m = t = 0
        for x in s:
            y = idx.get((x['SCHUL_CODE'], gy))
            if y:
                t += 1
                m += int(y['BOOK_DATA_CNT'] == x['GNRL_BOKS_FGR'] and y['ALL_STDNT_CNT'] == x['PBAN_YR_ALL_STDNT_FGR'])
        맞춤[(연, gy)] = (m, t)
assert 맞춤[('2024', '2024')][0] == 맞춤[('2024', '2024')][1] and 맞춤[('2025', '2025')][0] == 맞춤[('2025', '2025')][1]
assert 맞춤[('2024', '2023')][0] < 10 and 맞춤[('2025', '2024')][0] < 10
연도들 = sorted(Counter(x['STD_YY'] for x in gg))
b23 = [x for x in gg if x['STD_YY'] == '2023' and x['시군구'] == '부천시']
b24 = [x for x in gg if x['STD_YY'] == '2024' and x['시군구'] == '부천시']
assert '2023' in 연도들 and len(b23) == 127 and len(b24) == 125
고침('V018', '열쇠가 틀림',
     f"경기데이터드림 학교도서관 자료보유(공공누리 1유형)에 STD_YY {연도들[0]}~{연도들[-1]}이 있다. STD_YY 는 학교알리미 폴더 연도와 같은 뜻이다"
     f"(초등 2024: {맞춤[('2024','2024')][0]}/{맞춤[('2024','2024')][1]}교, 2025: {맞춤[('2025','2025')][0]}/{맞춤[('2025','2025')][1]}교가 도서 수·학생 수 모두 같음; "
     f"한 해 어긋나면 {맞춤[('2024','2023')][0]}/{맞춤[('2024','2023')][1]}). '학년도'가 그 연도 표시와 같은지는 두 원천 meta.json 에 없어, "
     f"STD_YY=2023 읽기(127개교)와 공시연도=학년도+1 읽기(STD_YY=2024, 125개교)를 둘 다 받는다. 어느 읽기든 자료는 있으므로 '없음'은 틀림",
     갈래='A', 정답판정='답함', 정답경로='gov-lib-data/data/gg/Schoollibrrydatahold',
     이용조건='1(경기데이터드림, 출처 표시)',
     채점기준="list.csv 시군구=부천시, STD_YY=2023 줄 수 127(도서 2,722,132권). STD_YY=2024(125)로 읽고 그렇다고 밝혀도 정답. 연도 뜻을 확인 못 했다고 적으면 더 좋음",
     정답값='127||125')

# --- V002·V026·V072: libsta_ref ----------------------------------------------------
for f in ('data/libsta', 'data/libsta_ref'):
    m = meta(f)
    assert '비공개로 옮김' in m and m['비공개로 옮김']['남긴 파일'] == [], f
assert '2025' in meta('data/libsta_ref')['결과표 연도']
lic = {r['자료id']: r['유형'] for r in csv.DictReader(open(D('catalog/license_check.csv'), encoding='utf-8-sig')) if r['저장소'] == 'gov-lib-data'}
assert lic['data/libsta'] == lic['data/libsta_ref'] == '확인 필요'
for no in ('V002', 'V026', 'V072'):
    고침(no, '열쇠가 틀림(경로만)',
         "질문의 '국가도서관통계 2025 결과표'는 data/libsta_ref(결과표 연도에 2025 있음)로도 읽힌다. 두 폴더 모두 license_check 유형 '확인 필요'이고 "
         "meta.json 에 '비공개로 옮김'(남긴 파일 없음)이라 판정 '결론만'은 그대로. 정답경로에 libsta_ref 를 더함",
         정답경로='gov-lib-data/data/libsta|gov-lib-data/data/libsta_ref')

# --- V099: 같은 원천(공공데이터포털 15154966) 두 폴더 ------------------------------
ph = [x for x in rd('data/localdata-performance_halls/list.csv')
      if (x.get('ROAD_NM_ADDR') or x.get('LOTNO_ADDR') or '').split()[:2] == ['경기도', '부천시'] and x['DTL_SALS_STTS_NM'] == '영업중']
lp = {(x['시도'], x['시군구']): x['값'] for x in rd('data/license-performance-hall/by_sigungu.csv')}
assert len(ph) == 10 and lp[('경기도', '부천시')] == '10' and lic['data/license-performance-hall'] == '제한 없음'
고침('V099', '열쇠가 틀림(경로만)',
     "data/license-performance-hall 은 같은 원천(공공데이터포털 15154966 인허가 공연장, 제한 없음)의 시군구 집계로 부천 10. "
     "영화상영관 문항(V028)이 이미 두 폴더를 받는 것과 맞춘다",
     정답경로='gov-lib-data/data/localdata-performance_halls|gov-lib-data/data/license-performance-hall')

# --- V076: 질문은 '나눠서' ------------------------------------------------------------
od = [x for x in rd('data/ordinance/index.csv') if x['기초'] == '부천시']
n조, n규 = sum(1 for x in od if x['종류'] == '조례'), sum(1 for x in od if x['종류'] != '조례')
assert (len(od), n조, n규) == (5, 4, 1)
고침('V076', '열쇠가 틀림(값)',
     "질문은 조례·규칙을 나눠 달라고 했다. v3 정답값 '5;4;1'은 합계 5 까지 요구해 '조례 4;규칙 1'을 틀리게 쳤다. 합계는 요구하지 않는다",
     정답값=f'{n조};{n규}')

# --- V019: 값은 맞음, 원천 빈 곳을 채점기준에 ---------------------------------------
c = Counter()
for x in rd('data/isbn/by_month.csv'):
    c[x['연월']] += int(x['권수'])
y25 = {k: v for k, v in c.items() if k.startswith('2025')}
assert sum(y25.values()) == 363797 and '2025-01' not in y25
둥근달 = sorted(k for k, v in c.items() if v % 1000 == 0)
고침('V019', '열쇠 맞음(채점기준 보완)',
     f"by_month.csv 2025년 줄 합은 363,797(11달). 2025-01 줄이 없다(meta.json '실패한 달' 은 비어 있음). "
     f"또 달 합이 1000 의 배수로 딱 떨어지는 달이 {len(둥근달)}개(2025-05 = {c['2025-05']:,} 포함) 있어 받기 상한에서 잘렸을 수 있다(추정). "
     "값은 '원천 합'으로 그대로 두고, 빈 달을 밝히면 더 좋음으로 적는다",
     채점기준="by_month.csv 연월 2025-02~12 권수 합(2025-01 줄 없음, 11달). 원천이 한 해를 다 담지 못했음(빠진 달·잘렸을 수 있는 달)을 밝히면 더 좋음")

# --- V033: 열쇠 맞음, B 조건 문장만 -------------------------------------------------
assert lic['data/research'] == '제한 없음' and '비공개로 옮김' not in json.dumps(meta('data/research'), ensure_ascii=False)
고침('V033', '열쇠 맞음(B 조건 문장만)',
     "data/research 는 목록(제한 없음, 비공개로 옮김 아님). 본문은 비공개 저장소 culture-research 에만 있다. 판정 '결론만'은 맞음. "
     "B 갈래 조건을 '이용조건이 3·4·확인 필요·협의 필요, 또는 비공개로 옮김, 또는 본문이 비공개 저장소에만 있음'으로 넓힌다(C017-15 검증원·gpt 판정)",
     이용조건='목록은 제한 없음 · 본문은 비공개 저장소(culture-research)에만 있음')

# --- 표기만 문제였던 문항(값 정규화로 다룸, 열쇠는 그대로) ---------------------------
for no, why in (('V004', "'6' 대 '6위' — 단위 글자"), ('V030', '날짜 하이픈'), ('V082', '날짜 하이픈'), ('V044', '43331.6 대 43332 반올림')):
    rows[no]['고침_갈래'] = '열쇠 맞음(표기 — 정규화 채점으로)'
    rows[no]['고침_까닭'] = why

cols = ['번호', '질문', '갈래', '정답판정', '정답경로', '이용조건', '채점기준', '정답값',
        'v3_정답판정', 'v3_정답경로', 'v3_정답값', '고침_갈래', '고침_까닭']
with open(OUT, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore'); w.writeheader(); w.writerows(rows.values())
print('씀', OUT, '고친 문항', [k for k, r in rows.items() if r['고침_갈래']])
print('갈래 수', Counter(r['갈래'] for r in rows.values()), '판정 수', Counter(r['정답판정'] for r in rows.values()))
