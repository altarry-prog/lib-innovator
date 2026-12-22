#!/usr/bin/env python3
"""P050 셋째 바퀴 — 204곳 조례만 보고 휴관일을 (가)요일 (가′)별표 (나)규칙으로 (다)장이 (라)언급 없음 으로 가른다.
정의: lab/board/P050/본추정_정의.md (규칙 v3). 글자 대조이고 법적 판정이 아니다.
쓰는 법: python3 code/P050_조례네갈래_0921.py          → 표·집계
        python3 code/P050_조례네갈래_0921.py 표본     → 눈으로 볼 30곳의 휴관 글(판정은 안 보임)
"""
import collections, csv, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.environ.get('LAB_DATA') or os.path.abspath(os.path.join(HERE, '..', '..'))
ROOT = os.path.join(LAB, 'gov-lib-data')
OUT = os.path.join(HERE, '..', 'lab', 'board', 'P050')
MODE = sys.argv[1] if len(sys.argv) > 1 else ''
sys.path.insert(0, HERE)
sys.argv = [sys.argv[0], ROOT, OUT]
import P023_204판_0821 as B  # noqa: E402  (204곳 분모)
sys.argv = sys.argv[:1]
os.environ.setdefault('CULTURE_STANDARD', os.path.join(LAB, 'culture-standard'))
os.environ.setdefault('GOV_LIB_DATA', ROOT)
from P050_휴관요일_층 import RANGE, EXCEPT, OVERLAP, TRIG, DAYS, CLOCK, DAY, HEAD, clean  # noqa: E402

RULE = re.compile(r'규칙(?:으로|에서|에)\s*(?:따로|별도로)?\s*정')
# (?<![조한]) : '조정할'·'한정하' 속의 '정할'·'정하' 를 잡던 코드 잘못을 고침(정의는 처음부터 '조정' 을 넣지 않음)
CHIEF = re.compile(HEAD + r'.{0,25}?(?:(?<![조한])정[하한할]|지정|결정|고시)|규정으로\s*(?:따로|별도로)?\s*정')
ORDER = ['가 요일', '가′ 별표', '나 규칙으로', '다 장이', '라1 휴관 낱말만', '라2 휴관 없음', '조례 없음']


def dayhits(arts):
    out = []
    for no, ti, bd in arts:
        bd = clean(bd)
        if '휴관' not in ti + bd:
            continue
        for ln in bd.split('\n'):
            s = OVERLAP.sub(' ', EXCEPT.sub(' ', RANGE.sub(' ', ln)))
            a = re.search(r'[월화수목금]요일', s) and (not CLOCK.search(s) or '휴관' in s)
            b = '휴관' in ti and not CLOCK.search(s) and TRIG.search(s)
            if a or b:
                out.append((f'{no}({ti})', ln.strip(), {c for m in DAYS.finditer(s) for c in m.group(1).replace('요일', '') if c in DAY}))
    return out


def judge(arts):
    f = collections.OrderedDict()
    d = dayhits(arts)
    if d:
        f['가 요일'] = d[0][0]
    has = False
    for no, ti, bd in arts:
        bd = clean(bd)
        if '휴관' not in ti + bd:
            continue
        has = True
        for ln in bd.split('\n'):
            if '휴관' not in ln and '휴관' not in ti:
                continue
            if '별표' in ln: f.setdefault('가′ 별표', f'{no}({ti})')
            if RULE.search(ln): f.setdefault('나 규칙으로', f'{no}({ti})')
            if '임시' not in ln and CHIEF.search(ln): f.setdefault('다 장이', f'{no}({ti})')
    lab = next((x for x in ORDER[:4] if x in f), '라1 휴관 낱말만' if has else '라2 휴관 없음')
    return lab, f, d


def rules():
    R = collections.defaultdict(list)
    for r in csv.DictReader(open(B.O + 'index.csv', encoding='utf-8-sig')):
        nm = r['자치법규명'].replace(' ', '')
        if r['종류'] != '규칙' or r['기초'].startswith('_') or '도서관' not in nm or B.M.NAME_OUT.search(nm):
            continue
        k = (B.GJ if r['광역'] in ('전라남도', '광주광역시') else r['광역'], r['기초'])
        R[k].append(B.M.split_articles(B.M.strip_front(open(B.O + 'text/' + r['경로'] + '.md', encoding='utf-8').read())))
    return R


def main():
    den, _ = B.load(True)
    keys = sorted(den)
    A = {k: [a for _, x in den[k] for a in x] for k in keys}
    if MODE == '표본':
        for i, k in enumerate(random.Random(50).sample(keys, 30), 1):
            print(f'\n### {i} {k[0]} {k[1]}  조례 {len(den[k])}개, 조 {len(A[k])}개')
            for no, ti, bd in A[k]:
                if '휴관' in ti + bd or re.search('휴무|정기휴일|쉬는 날', bd):
                    print(f'  [{no} {ti}]', re.sub(r'\s*\n\s*', ' / ', clean(bd).strip())[:900])
        return
    R = rules()
    rows = {}
    for k in keys:
        lab, f, d = judge(A[k])
        g = [x for a in R.get(k, []) for x in dayhits(a)]
        rows[k] = dict(lab=lab, f=f, d=d, g=g, r='규칙 없음' if k not in R else '요일 있음' if g else '요일 없음')
    n = len(keys)
    C = collections.Counter(v['lab'] for v in rows.values())
    print('분모', n, {x: f'{C[x]} ({C[x]/n:.1%})' for x in ORDER[:6]})
    print('경기', dict(collections.Counter(v['lab'] for k, v in rows.items() if k[0] == '경기도')))
    print('겹친 곳', collections.Counter('+'.join(x[0:2].strip() for x in v['f']) for v in rows.values() if len(v['f']) > 1))
    X = collections.Counter((v['lab'], v['r']) for v in rows.values())
    for x in ORDER[:6]:
        print('  ', x, {r: X[(x, r)] for r in ('요일 있음', '요일 없음', '규칙 없음')})
    print('부천', rows[('경기도', '부천시')])
    old = {(B.GJ if r['광역'] in ('전라남도', '광주광역시') else r['광역'], r['기초']): r for r in csv.DictReader(open(os.path.join(OUT, 'P050_지자체별_층.csv'), encoding='utf-8-sig'))}
    print('앞 바퀴 ①조례와 다른 곳', [(k, rows[k]['lab'], old.get(k, {}).get('층_넓은')) for k in keys if (rows[k]['lab'][:2] == '가 ') != (old.get(k, {}).get('층_넓은') == '①조례')], '· 옛 표에 없는 곳', [k for k in keys if k not in old])
    print('앞 바퀴 규칙 요일과 다른 곳', [(k, rows[k]['r'], old[k]['요일_규칙_넓은']) for k in keys if k in old and bool(rows[k]['g']) != bool(old[k]['요일_규칙_넓은'])])
    f = lambda L: ''.join(c for c in DAY if any(c in x[2] for x in L))
    M = []
    for r in csv.DictReader(open(os.path.join(OUT, 'P050_규칙D_월요일전관휴관_층.csv'), encoding='utf-8-sig')):
        k = (B.GJ if r['시도'] in ('전라남도', '광주광역시') else r['시도'], r['시군구'])
        M.append((k, rows.get(k)))
    print('\n30곳', len(M), dict(collections.Counter(v['lab'] if v else '조례 없음' for _, v in M)), dict(collections.Counter((v['lab'], v['r']) if v else '조례 없음' for _, v in M)))
    for k, v in M:
        print('  ', *k, v and (v['lab'], v['r'], f(v['d']), f(v['g']), (v['d'][0][0] if v['d'] else dict(v['f']))))
    mon = {k for k, _ in M}
    with open(os.path.join(OUT, 'P050_조례네갈래_204곳_0921.csv'), 'w', encoding='utf-8-sig', newline='') as fo:
        w = csv.writer(fo)
        w.writerow(['광역', '기초', '조례_갈래', '함께_맞은_갈래', '근거_조(조례)', '조례에_적힌_요일', '시행규칙', '시행규칙에_적힌_요일', '월요일_전관휴관_30곳'])
        for k in keys:
            v = rows[k]
            w.writerow([*k, v['lab'], '+'.join(v['f']), v['f'].get(v['lab'], ''), f(v['d']), v['r'], f(v['g']), int(k in mon)])


if __name__ == '__main__':
    main()
