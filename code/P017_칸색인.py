#!/usr/bin/env python3
"""P017(P052 흡수) 칸 색인 — 자료마다 칸 이름을 모으고, "색인만 보면 못 찾는 시각 자료"를 센다 (2026-12-22 08:21, 연구원)

  python3 code/P017_칸색인.py <자료 저장소들이 든 폴더> [--표본 <출력.csv>]
    → lab/board/P017/칸색인.csv (칸 이름과 메타만, 자료 값은 넣지 않음) + 셈을 화면에.
    --표본: 눈으로 볼 40+20개를 값 보기와 함께 씀(값이 들어 있으니 저장소 밖 임시 폴더에만).

본 추정(세기 전에 정함. 다만 칸 이름 낱말의 빈도표는 규칙을 만들려고 먼저 봤다):
 분모   catalog/all_index.json '자료' 가운데 칸 이름을 알 수 있는 것.
 칸 이름 ① 폴더의 latest.csv.gz, 없으면 list.csv 의 첫 줄 ② 없으면 폴더 안 다른 CSV(.csv·.csv.gz, by_sigungu.csv 빼고,
        자기 meta.json 이 있는 아래 폴더는 빼고) 첫 줄의 합집합 ③ 없으면 meta.json 의 '남긴 칸'/'남긴칸' ④ 없으면 모름.
        gov-lib-data 의 색인 폴더가 그대로 없으면 앞에 data/ 를 붙인다.
 시각 칸 칸 이름에서 빈칸을 지운 뒤, 넣음 식에 걸리고 뺌 식에 안 걸리는 칸.
 시각 자료 시각 칸이 하나라도 있는 자료.
 못 찾음  시각 자료인데 색인의 '자료'(제목) 글에 넣음 식이 하나도 안 걸리는 것(뺌 식은 쓰지 않음 = 색인에 너그럽게).
"""
import collections, csv, gzip, io, json, os, random, re, sys

csv.field_size_limit(10 ** 9)
넣음 = re.compile(r'시각|시간|요일|일시|휴관|휴무|휴장|휴업일|쉬는날|HHMM|TIME|RSTDE', re.I)
뺌 = re.compile(
    r'(등록|수정|생성|작성|갱신|변경|배포|입력|수집|추출|처리|저장)\s*(일시|시간|시각)'       # 자료 관리용 시각
    r'|created|modified|update|regist|reg_|collect|timestamp'
    r'|재생|소요|총.*시간|시간수|시수|기준시간|단위시간|고용기간|상영시간|러닝|runtime|playtime|시간비율'   # 길이(몇 시간)
    r'|시간\((분|초|시|시간)\)|시간_?(분|초)$'
    r'|요금|금액|사용료|이용료|대관료|수강료|인원|횟수|건수|비율|비중|면적|주소|시간외|시간강사|시간제', re.I)   # 값이 시각이 아님
머리의심 = re.compile(r'^[\d.,:\-/%\s]+$')
가림 = re.compile(r'\d{2,4}-\d{3,4}-\d{4}|@|\d{2,3}\.\d{5,}')

값시각 = re.compile(r'(?<!\d)([01]?\d|2[0-4]):[0-5]\d|(?<!\d)([01]?\d|2[0-4])\s*시(?![가-힣])')
값요일 = re.compile(r'[월화수목금토일]요일|매주|연중무휴|^\s*[월화수목금토일](\s*[,~·\-/+]?\s*[월화수목금토일])*\s*$')


def 시각칸인가(k):
    k = re.sub(r'\s+', '', k)
    return bool(넣음.search(k)) and not 뺌.search(k)


def 열기(p):
    raw = gzip.open(p, 'rb') if p.endswith('.gz') else open(p, 'rb')
    return io.TextIOWrapper(raw, encoding='utf-8-sig', errors='replace', newline='')


def 읽기(p, n=0):
    with 열기(p) as f:
        r = csv.reader(f)
        머리 = next(r, [])
        줄 = []
        for x in r:
            if len(줄) >= n:
                break
            줄.append(x)
    return [h.strip() for h in 머리], 줄


def 폴더(뿌리, x):
    b = os.path.join(뿌리, x['저장소'], x['폴더'])
    return b if os.path.isdir(b) else os.path.join(뿌리, x['저장소'], 'data', x['폴더'])


def 파일들(b):
    for n in ('latest.csv.gz', 'list.csv'):
        if os.path.exists(os.path.join(b, n)):
            return [os.path.join(b, n)]
    out = []
    for d, ds, fs in os.walk(b):
        if d != b and 'meta.json' in fs:
            ds[:] = []
            continue
        ds.sort()
        out += [os.path.join(d, f) for f in sorted(fs) if f.endswith(('.csv', '.csv.gz')) and f != 'by_sigungu.csv']
    return out


def 만들기(뿌리):
    색인 = json.load(open(os.path.join(뿌리, 'gov-lib-data/catalog/all_index.json'), encoding='utf-8'))['자료']
    유형 = {(r['저장소'], r['자료id']): r['유형'] for r in
          csv.DictReader(open(os.path.join(뿌리, 'gov-lib-data/catalog/license_check.csv'), encoding='utf-8-sig'))}
    표 = []
    for x in 색인:
        b = 폴더(뿌리, x)
        메타글 = ''
        메타 = {}
        if os.path.exists(os.path.join(b, 'meta.json')):
            메타글 = open(os.path.join(b, 'meta.json'), encoding='utf-8').read()
            메타 = json.loads(메타글)
        메타칸 = [str(k).strip() for k in (메타.get('남긴 칸') or 메타.get('남긴칸') or [])]
        fs = 파일들(b) if os.path.isdir(b) else []
        칸 = []
        for p in fs:
            for h in 읽기(p)[0]:
                if h and h not in 칸:
                    칸.append(h)
        출처 = '파일 머리줄' if 칸 else ('meta 남긴칸' if 메타칸 else '모름')
        칸 = 칸 or [k for k in dict.fromkeys(메타칸) if k]
        의심 = bool(칸) and sum(bool(머리의심.match(k)) for k in 칸) * 3 >= len(칸)
        표.append(dict(x=x, b=b, 칸=칸, 출처=출처, 메타칸=메타칸, 의심=의심, fs=fs,
                      시각=[k for k in 칸 if 시각칸인가(k)], 제목=bool(넣음.search(re.sub(r'\s+', '', x['자료']))),
                      유형=유형.get((x['저장소'], x['폴더']), ''), 비공개='비공개로 옮김' in 메타글))
    return 표


def 쓰기(표, 뿌리, 파일):
    with open(파일, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['저장소', '자료id', '자료', '파일', '칸출처', '칸수', '칸이름', '시각칸', '제목에시각낱말', '이용조건유형', '비공개로옮김'])
        for r in 표:
            이름 = ['(가림)' if 가림.search(k) else re.sub(r'[\s|]+', ' ', k)[:40] for k in r['칸']]
            if r['의심']:
                글 = '(첫 줄이 칸 이름이 아닌 것으로 보여 싣지 않음)'
            else:
                글 = '|'.join(이름[:80]) + (f'|…(모두 {len(이름)}칸)' if len(이름) > 80 else '')
            길 = [os.path.relpath(p, os.path.join(뿌리, r['x']['저장소'])) for p in r['fs']]
            w.writerow([r['x']['저장소'], r['x']['폴더'], re.sub(r'\s+', ' ', r['x']['자료']),
                        (길[0] if 길 else '') + (f' 외 {len(길) - 1}개' if len(길) > 1 else ''),
                        r['출처'], len(r['칸']), 글, '' if r['의심'] else '|'.join(re.sub(r'\s+', ' ', k)[:40] for k in r['시각'][:40]),
                        int(r['제목']), r['유형'], int(r['비공개'])])


def 값으로(r):
    """값이 시각·요일인 칸 이름(앞 300줄, 빈칸 아닌 값 5개 이상 중 절반 이상). 자정만 찍힌 값은 뺀다."""
    out = {}
    for p in r['fs']:
        머리, 줄 = 읽기(p, 300)
        for i, h in enumerate(머리):
            v = [z[i].strip() for z in 줄 if i < len(z) and z[i].strip()]
            if len(v) < 5:
                continue
            t = [s for s in v if (값시각.search(re.sub(r'\s0?0:00(:00(\.0+)?)?$', '', s)) or 값요일.search(s))]
            if len(t) * 2 >= len(v):
                out[h] = v[0]
    return out


if __name__ == '__main__':
    뿌리 = sys.argv[1]
    여기 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    표 = 만들기(뿌리)
    쓰기(표, 뿌리, os.path.join(여기, 'lab/board/P017/칸색인.csv'))
    앎 = [r for r in 표 if r['칸']]
    T = [r for r in 앎 if r['시각']]
    못 = [r for r in T if not r['제목']]
    print('색인 자료', len(표), '| 색인 항목 이름', sorted({k for r in 표 for k in r['x']}))
    print('칸 앎', len(앎), collections.Counter(r['출처'] for r in 표), '머리줄 의심', sum(r['의심'] for r in 앎))
    for 이름, S in [('모두', 앎)] + [(s, [r for r in 앎 if r['x']['저장소'] == s]) for s in ('culture-files', 'culture-standard', 'gov-lib-data')]:
        t = [r for r in S if r['시각']]
        print(이름, '분모', len(S), '시각 자료', len(t), '못 찾음', sum(not r['제목'] for r in t))
    도 = [r for r in 앎 if '도서관' in r['x']['자료']]
    print('제목에 도서관: 분모', len(도), '시각', sum(bool(r['시각']) for r in 도), '못 찾음', sum(bool(r['시각']) and not r['제목'] for r in 도))
    print('제목에 시각 낱말', sum(r['제목'] for r in 앎), '그중 시각 칸 없음', sum(r['제목'] and not r['시각'] for r in 앎))
    print('P051 자료가 못 찾음 목록에:', any(r['x']['폴더'] == 'data/15111938' for r in 못))
    같 = [r for r in 표 if r['출처'] == '파일 머리줄' and r['메타칸'] and len(r['fs']) == 1]
    print('맞춰 보기: 머리줄 칸 묶음 = meta 남긴칸 묶음', sum(set(r['칸']) == set(r['메타칸']) for r in 같), '/', len(같))
    if '--표본' in sys.argv:
        # 표본: 폴더 이름 차례(저장소, 폴더)로 세운 뒤 random.Random(20261222) 로 못 찾음 40개, 이어서 시각 칸 없는 자료 20개
        rng = random.Random(20261222)
        키 = lambda r: (r['x']['저장소'], r['x']['폴더'])
        A = rng.sample(sorted(못, key=키), 40)
        B = rng.sample(sorted([r for r in 앎 if not r['시각']], key=키), 20)
        with open(sys.argv[sys.argv.index('--표본') + 1], 'w', encoding='utf-8') as f:
            for 묶, S in (('A', A), ('B', B)):
                for n, r in enumerate(S, 1):
                    f.write(f"## {묶}{n} {키(r)} {r['x']['자료']} [{r['출처']}]\n")
                    보기 = {}
                    for p in r['fs'][:1]:
                        머리, 줄 = 읽기(p, 300)
                        for i, h in enumerate(머리):
                            보기[h] = list(dict.fromkeys(z[i][:30] for z in 줄 if i < len(z) and z[i].strip()))[:3]
                    if 묶 == 'A':
                        f.write('   ' + '; '.join(f'{k}={보기.get(k)}' for k in r['시각'][:4]) + '\n')
                    else:
                        f.write('   ' + '; '.join(f'{k}={v[:1]}' for k, v in list(보기.items())[:14]) + (' | '.join(r['칸'][:14]) if not 보기 else '') + '\n')
        # 이름과 따로, 값으로 가린 시각 칸과 견줌
        파 = [r for r in 앎 if r['출처'] == '파일 머리줄']
        둘 = 값만 = 이름만 = 둘못 = 0
        관리식 = re.compile(r'등록|수정|생성|변경|갱신|추가날짜|시점|reg|rgst|updt|mdf|chg|inpt|crt', re.I)   # 자료 관리용 날짜 칸
        놓친자료 = []
        놓친 = collections.Counter()
        for r in 파:
            v = 값으로(r)
            관리 = {k for k in v if 뺌.search(re.sub(r'\s+', '', k))}
            v = set(v) - 관리
            if v & set(r['시각']): 둘 += 1; 둘못 += not r['제목']
            elif v: 값만 += 1; 놓친.update(v); 놓친자료 += [(r['x']['폴더'], sorted(k for k in v if not 관리식.search(k)))]
            elif r['시각']: 이름만 += 1
        print('값으로 견줌(파일 있는', len(파), '): 둘 다', 둘, '값만', 값만, '이름만', 이름만)
        print('  이름과 값이 같은 칸에서 모두 맞은 자료', 둘, '그중 제목에 낱말 없음', 둘못)
        놓친자료 = [z for z in 놓친자료 if z[1]]
        print('  값만 걸린 자료 중 관리용 날짜 칸을 뺀 것', len(놓친자료)); [print('   ', *z) for z in 놓친자료]
        print('이름 규칙이 놓친 칸', 놓친.most_common(60))
