"""P111 C111-01~03 다시 셈 (검증원-2, 2026-12-23 08:21 바퀴).
원천: gov-lib-data data/g2b_culture bid*.csv · result*.csv (조달청 나라장터 API, 이용허락범위 제한 없음).
주장 문장과 시험.md 2~6절만 보고 씀. 업체 칸(opengCorpInfo)은 읽지 않는다. 기관별 값은 찍지 않는다.
"""
import csv, glob, hashlib, math, os, sys
from collections import defaultdict
from datetime import datetime

D = os.environ.get('G2B', '/home/claude/gov-lib-data/data/g2b_culture')
BC = '_id bidNtceNo bidNtceNm bidNtceDt dminsttCd ntceKindNm reNtceYn befBidBbancNo bidMethdNm sucsfbidMthdNm pubPrcrmntClsfcNm presmptPrce'.split()
RC = 'bidNtceNo opengDt progrsDivCdNm'.split()


def load(pat, cols):
    out = []
    for f in sorted(glob.glob(f'{D}/{pat}')):
        with open(f, encoding='utf-8-sig', newline='') as fh:
            rd = csv.reader(fh)
            h = next(rd)
            ix = [h.index(c) for c in cols]
            out += [{c: row[i] for c, i in zip(cols, ix)} for row in rd]
    return out


csv.field_size_limit(sys.maxsize)
bid, res = load('bid*.csv', BC), load('result*.csv', RC)
R = {r['bidNtceNo']: r for r in res}
assert len(R) == len(res)                       # 결과는 번호마다 한 줄
T = lambda s: datetime.strptime(s, '%Y-%m-%d %H:%M:%S')
low, zero = {}, {}
for b in bid:
    n, c = b['bidNtceNo'], b['_id'][-3:]
    b['c'], b['t'] = c, T(b['bidNtceDt'])
    b['key'] = (b['dminsttCd'], ''.join(x for x in b['bidNtceNm'] if x.isalnum()))
    if n not in low or c < low[n]['c']:
        low[n] = b
    if b['_id'].endswith('-000'):
        assert n not in zero                    # 차수 000 은 번호마다 많아야 한 줄
        zero[n] = b
grp = defaultdict(list)
for b in low.values():
    grp[b['key']].append(b)
point = defaultdict(list)                       # 앞 번호 -> 그 번호를 가리키는 다른 번호
for b in bid:
    p = b['befBidBbancNo'].strip()
    if p and p != b['bidNtceNo']:
        point[p].append(b)


def prior(b, mode):
    for o in grp[b['key']]:
        if o['bidNtceNo'] == b['bidNtceNo']:
            continue
        if mode == 'sec':                       # 시각까지 견줌, 차이 180일 0초까지
            if o['t'] < b['t'] and (b['t'] - o['t']).total_seconds() <= 180 * 86400: return True
        elif mode == 'floor':                   # 시각으로 이르고, 차이의 온 날수 <=180
            if o['t'] < b['t'] and (b['t'] - o['t']).days <= 180: return True
        elif mode == 'mixed':                   # 시각으로 이르고, 날짜끼리 뺀 차이 <=180
            if o['t'] < b['t'] and (b['t'].date() - o['t'].date()).days <= 180: return True
        elif mode == 'date':                    # 날짜만(같은 날은 이르지 않음)
            if 0 < (b['t'].date() - o['t'].date()).days <= 180: return True
        elif mode == 'date0':                   # 날짜만(같은 날도 앞선 것으로)
            if 0 <= (b['t'].date() - o['t'].date()).days <= 180: return True
    return False


def sample(mode):
    tr, te = [], []
    for n, b in zero.items():
        if b['ntceKindNm'] != '등록공고' or b['reNtceYn'] != 'N' or b['befBidBbancNo'].strip(): continue
        if any(w in b['bidNtceNm'] for w in ('재공고', '재입찰', '재공모')): continue
        if b['bidMethdNm'].startswith('전자시담') or b['sucsfbidMthdNm'].startswith('수의시담'): continue
        r = R.get(n)
        if not r or r['progrsDivCdNm'] not in ('유찰', '개찰완료'): continue
        if mode and prior(b, mode): continue
        b['y'] = int(r['progrsDivCdNm'] == '유찰')
        b['y2'] = int(b['y'] or any(o['t'] > b['t'] for o in point.get(n, ())))
        if b['bidNtceDt'][:10] >= '2023-01-01': te.append(b)
        elif r['opengDt'][:10] <= '2022-12-31': tr.append(b)
    return tr, te


SHA = lambda b: hashlib.sha256(('P111|' + b['bidNtceNo']).encode()).hexdigest()


def rates(tr, k, y):
    g = sum(b[y] for b in tr) / len(tr)
    a = defaultdict(lambda: [0, 0])
    for b in tr:
        a[k(b)][0] += b[y]; a[k(b)][1] += 1
    return lambda b: (a[k(b)][0] + 10 * g) / (a[k(b)][1] + 10) if k(b) in a else g


def score(tr, te, ytr='y', yte='y'):
    m = math.ceil(len(te) / 10)
    fs = {'기관': rates(tr, lambda b: b['dminsttCd'], ytr),
          '품목x방법': rates(tr, lambda b: (b['pubPrcrmntClsfcNm'], b['sucsfbidMthdNm']), ytr),
          '금액': lambda b: float(b['presmptPrce'] or 0)}
    base = sum(b[yte] for b in te)
    out = [f'무작위 {base}/{len(te)}={base/len(te):.2%}']
    for nm, f in fs.items():
        h = sum(b[yte] for b in sorted(te, key=lambda b: (-f(b), SHA(b)))[:m])
        out.append(f'{nm} {h}/{m}={h/m:.2%} (차 {100*(h/m-base/len(te)):+.1f}%p)')
    return ' | '.join(out)


lib = lambda te: [b for b in te if '도서관' in b['bidNtceNm'] or '독서' in b['bidNtceNm']]
for mode in ('mixed', 'sec', 'floor', 'date', 'date0', None):
    tr, te = sample(mode)
    print(f'[{mode}] 익힘 {len(tr)}/{sum(b["y"] for b in tr)}  시험 {len(te)}/{sum(b["y"] for b in te)}')
    print('  전체  ', score(tr, te)); print('  도서관', score(tr, lib(te)))
tr, te = sample('mixed')
print('-- 정답 흐림: 개찰완료인데 뒤 공고가 가리킴')
for nm, s in (('익힘', tr), ('시험', te), ('시험 도서관·독서', lib(te))):
    z = [b for b in s if not b['y']]
    print(nm, sum(b['y2'] for b in z), '/', len(z), '| 시각을 안 따지면', sum(b['bidNtceNo'] in point for b in z),
          '| 유찰 가운데 뒤 재공고 있음', sum(b['y'] and b['bidNtceNo'] in point for b in s))
for nm, a, c in (('둘 다 고침', 'y2', 'y2'), ('시험만 고침', 'y', 'y2')):
    print(nm, score(tr, te, a, c)); print('  도서관', score(tr, lib(te), a, c))
# 공고일이 같은 묶음 등 참고 셈
print('익힘에 없는 기관(시험)', sum(b['dminsttCd'] not in {x['dminsttCd'] for x in tr} for b in te), '금액 빈칸', sum(b['presmptPrce'] == '' for b in te))
