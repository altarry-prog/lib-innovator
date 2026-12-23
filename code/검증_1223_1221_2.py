"""P111 검증(검증원 2, 2026-12-23 12:21) — 주장 문장과 원천만 보고 새로 짠 셈. 연구원의 셈 코드는 읽지 않았다.
쓰는 법: python3 code/검증_1223_1221_2.py <07|09|05|05h|08> <gov-lib-data 폴더>   [08 이면 볼 해들]
(05h·08 은 해법 프로그램을 불러 점수를 받는다)
result 의 opengCorpInfo(업체)는 읽자마자 버린다."""
import csv, glob, hashlib, math, os, sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta

def h(s): return hashlib.sha256(s.encode()).hexdigest()
def 읽기(뿌리, 갈래):
    for f in sorted(glob.glob(f'{뿌리}/data/g2b_culture/{갈래}*.csv')):
        with open(f, encoding='utf-8-sig', newline='') as fh:
            for r in csv.DictReader(fh):
                r.pop('opengCorpInfo', None)
                yield r
def 때(s):
    for f in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M', '%Y-%m-%d'):
        try: return datetime.strptime(s.strip(), f)
        except ValueError: pass
    return None

def 표본(뿌리):
    영, 첫 = {}, {}
    for r in 읽기(뿌리, 'bid'):
        n = r['bidNtceNo']; 차 = int(r['_id'].rsplit('-', 1)[1])
        if r['_id'].endswith('-000'): 영[n] = r
        if n not in 첫 or 차 < 첫[n][0]: 첫[n] = (차, r)
    끝 = {}
    for r in 읽기(뿌리, 'result'):
        if r['progrsDivCdNm'] in ('유찰', '개찰완료'):
            끝[r['bidNtceNo']] = (r['progrsDivCdNm'] == '유찰', r['opengDt'])
    이름 = lambda r: ''.join(c for c in r['bidNtceNm'] if c.isalnum())
    묶 = defaultdict(list)
    for n, (_, r) in 첫.items():
        묶[(r['dminsttCd'], 이름(r))].append((때(r['bidNtceDt']), n))
    out = []
    for n, r in 영.items():
        if r['ntceKindNm'] != '등록공고' or r['reNtceYn'] != 'N' or r['befBidBbancNo'].strip(): continue
        if any(w in r['bidNtceNm'] for w in ('재공고', '재입찰', '재공모')): continue
        t = 때(r['bidNtceDt'])
        if any(m != n and u and u < t and (t.date() - u.date()).days <= 180
               for u, m in 묶[(r['dminsttCd'], 이름(r))]): continue
        if r['bidMethdNm'].startswith('전자시담') or r['sucsfbidMthdNm'].startswith('수의시담'): continue
        if n not in 끝: continue
        out.append(dict(r, 유찰=끝[n][0], 개찰=끝[n][1], 해=r['bidNtceDt'][:4], 개찰해=끝[n][1][:4]))
    return out

def 짚기(rows, 점수, 동점):
    k = -(-len(rows) // 10)
    차례 = sorted(range(len(rows)), key=lambda i: (-점수[i], 동점(rows[i])))
    return sum(rows[i]['유찰'] for i in 차례[:k]), k
동점07 = lambda r: h('P111|' + r['bidNtceNo'])
섞기 = lambda r: h('P111|섞기' + r['bidNtceNo'])

def 표(배움, 칸):
    전 = sum(r['유찰'] for r in 배움) / len(배움)
    n, y = Counter(), Counter()
    for r in 배움:
        v = tuple(r[c] for c in 칸); n[v] += 1; y[v] += r['유찰']
    def f(r):
        v = tuple(r[c] for c in 칸)
        return (y[v] + 10 * 전) / (n[v] + 10) if v in n else 전
    return f
def 돈(r):
    try: return float(r['presmptPrce'].replace(',', '') or 0)
    except ValueError: return 0.0

def c07(S):
    print('표본', len(S), '유찰', sum(r['유찰'] for r in S))
    for Y in range(2019, 2026):
        배 = [r for r in S if r['해'] < str(Y) and '' < r['개찰해'] < str(Y)]
        시 = [r for r in S if r['해'] == str(Y)]
        a = list(map(표(배, ['dminsttCd']), 시))
        b = list(map(표(배, ['pubPrcrmntClsfcNm', 'sucsfbidMthdNm']), 시))
        d = list(map(표(배, ['bidMethdNm', 'prearngPrceDcsnMthdNm']), 시))
        벌 = {'ㄱ': a, 'ㄴ': b, 'ㄷ': list(map(돈, 시)), 'ㄹ': d,
             'ㅁ': [(x + y) / 2 for x, y in zip(a, b)], 'ㅂ': [x * y for x, y in zip(a, b)],
             'ㅅ': [(x + y) / 2 for x, y in zip(a, d)], 'ㅇ': [x * y for x, y in zip(a, d)]}
        값 = {k: 짚기(시, v, 동점07) for k, v in 벌.items()}
        m = max(값, key=lambda k: 값[k][0]); k = 값[m][1]
        print(Y, '배움', len(배), '시험', len(시), '가장 센', m, f'{값[m][0]}/{k} {값[m][0]/k:.1%}', {q: w[0] for q, w in 값.items()})

def 나눔(S):
    익 = [r for r in S if r['해'] <= '2022' and '' < r['개찰해'] <= '2022']
    시 = [r for r in S if r['해'] >= '2023']
    return 익, 시
def c09(S):
    익, 시 = 나눔(S)
    print('익힘', len(익), sum(r['유찰'] for r in 익), '시험', len(시), sum(r['유찰'] for r in 시))
    시.sort(key=섞기)
    D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '출품/시연/유찰-미리-알림/그냥AI')
    for f in ('해법-답', '나-1-답', '나-2-답', '나-3-답'):
        with open(f'{D}/{f}.csv', encoding='utf-8-sig') as fh: L = list(csv.DictReader(fh))
        p = {int(x['줄번호']): float(x['점수']) for x in L}
        assert len(L) == len(p) == len(시) and set(p) == set(range(1, len(시) + 1)), f
        x, k = 짚기(시, [p[i + 1] for i in range(len(시))], 동점07)
        print(f, f'{x}/{k} {x/k:.1%}', '서로 다른 점수', len(set(p.values())))
    x, k = 짚기(시, list(map(표(익, ['dminsttCd']), 시)), 동점07); print('수요기관', f'{x}/{k} {x/k:.1%}')

나눔05 = [('2021', '2022', '2022'), ('2019', '2020', '2022'), ('2018', '2019', '2022')]
def c05(S):
    익, _ = 나눔(S); 익.sort(key=섞기); print('익힘', len(익))
    for 끝, a, b in 나눔05:
        배 = [r for r in 익 if r['해'] <= 끝]; 시 = [r for r in 익 if a <= r['해'] <= b]
        for 열 in ('dminsttNm', 'dminsttCd'):
            for 이, 동 in (('섞은 차례', 섞기), ('P111|', 동점07)):
                x, k = 짚기(시, list(map(표(배, [열]), 시)), 동)
                print(끝, a, b, '배움', len(배), '시험', len(시), 열, 이, f'{x}/{k} {x/k:.1%}')

# --- 해법(code/P111_해법.py)은 주장이 가리키는 물건이라 그대로 불러 점수만 받는다. 방(표)·나눔·짚기·세기는 여기 것이다.
def 해법():
    import ast, importlib.util
    d = os.path.dirname(os.path.abspath(__file__))
    q = importlib.util.spec_from_file_location('haebeop', d + '/P111_해법.py'); m = importlib.util.module_from_spec(q); q.loader.exec_module(m)
    # 원래 칸 → 방의 칸 이름 짝만 P111_방.py 에서 글자로 읽는다(그 코드는 돌리지 않음)
    for n in ast.parse(open(d + '/P111_방.py', encoding='utf-8').read()).body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == '칸': return m, ast.literal_eval(n.value)
def 방표(m, 칸, rows):
    import pandas as pd
    d = pd.DataFrame([{v: ' '.join(r[k].split()) for k, v in 칸.items()} for r in rows]); d['유찰'] = [int(r['유찰']) for r in rows]
    return m.파생(d)
def 해법재기(m, 칸, 배, 시, 말):
    점 = m.익히기(방표(m, 칸, 배))(방표(m, 칸, 시).drop(columns='유찰'))
    x, k = 짚기(시, list(점), 섞기); print(말, '배움', len(배), '시험', len(시), f'해법 {x}/{k} {x/k:.1%}', '서로 다른 점수', len(set(점)), flush=True)
def c05h(S):
    m, 칸 = 해법(); 익, _ = 나눔(S); 익.sort(key=섞기)
    for 끝, a, b in 나눔05: 해법재기(m, 칸, [r for r in 익 if r['해'] <= 끝], [r for r in 익 if a <= r['해'] <= b], f'~{끝}→{a}~{b}')
def c08(S, 해들=tuple(map(int, sys.argv[3:])) or range(2019, 2026)):
    m, 칸 = 해법(); S = sorted(S, key=섞기)
    for Y in 해들:
        해법재기(m, 칸, [r for r in S if r['해'] < str(Y) and '' < r['개찰해'] < str(Y)], [r for r in S if r['해'] == str(Y)], Y)

if __name__ == '__main__':
    S = 표본(sys.argv[2]); {'07': c07, '09': c09, '05': c05, '05h': c05h, '08': c08}[sys.argv[1]](S)
