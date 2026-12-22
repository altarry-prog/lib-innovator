"""P069 심화(2026-12-22 15:25) — 순감(총람)을 실제 제적(국가도서관통계)과 맞대기.
원천: culture-research Release from-public 의 data_libsta.tar.gz(비공개로 옮긴 자료) → 결론만 쓴다. 이 스크립트는 합계·관 수만 찍는다.
쓰는 법: python3 code/P069_제적대조_1525.py <libsta 폴더(2023·2024·2025 가 든 곳)> <총람 옛판 csv> <총람 새판 csv>
"""
import csv, glob, sys, collections, os
D, CH_OLD, CH_NEW = sys.argv[1:4]
P = '소장자료_연간 증가 및 제적 자료 수_'
def n(s):
    s = (s or '').strip().replace(',', '')
    try: return float(s)
    except ValueError: return None
def g(r, a):
    # 2025년 판은 칸 이름이 '연간제적자료_'·'연간증가자료_' (수 가 빠짐)
    return n(r[P + a] if P + a in r else r[P + a.replace('자료수_', '자료_')])
def load(y):
    seen = {}; dup = collections.Counter(); sgg = {}
    for f in sorted(glob.glob(f'{D}/{y}/*.csv')):
        for r in csv.DictReader(open(f, encoding='utf-8-sig')):
            k = r['libCode'].strip(); dup[k] += 1
            rec = dict(B=(n(r['소장자료_도서자료수_국내서_합계']) or 0) + (n(r['소장자료_도서자료수_국외서_합계']) or 0),
                       W=g(r, '연간제적자료수_도서자료'),
                       G=(g(r, '연간증가자료수_도서자료_구입') or 0) + (g(r, '연간증가자료수_도서자료_기증') or 0),
                       f=os.path.basename(f)[:-4])
            if k in seen and (seen[k]['B'], seen[k]['W'], seen[k]['G']) != (rec['B'], rec['W'], rec['G']): seen[k]['bad'] = True
            seen.setdefault(k, rec)
    print(y, '줄', sum(dup.values()), '관 번호', len(seen), '두 번 넘게 나온 번호', sum(v > 1 for v in dup.values()), '그중 값이 서로 다른 번호', sum(1 for v in seen.values() if v.get('bad')))
    return {k: v for k, v in seen.items() if not v.get('bad')}
L = {y: load(y) for y in (2023, 2024, 2025)}
for y in (2023, 2024, 2025):
    v = L[y].values()
    print(y, '도서 합', int(sum(x['B'] for x in v)), '제적 도서 합', int(sum(x['W'] or 0 for x in v)), '증가 도서 합', int(sum(x['G'] for x in v)), '제적 빈칸', sum(x['W'] is None for x in v))
def pair(y0, y1):
    A, Bn = L[y0], L[y1]; ks = [k for k in A if k in Bn and A[k]['B'] > 0 and Bn[k]['B'] > 0 and Bn[k]['W'] is not None]
    print(f'--- {y0}→{y1} 이은 관', len(ks))
    res0 = res1 = 0; net = {}; wr = {}
    for k in ks:
        b0, b1, W, G = A[k]['B'], Bn[k]['B'], Bn[k]['W'], Bn[k]['G']
        r = (b1 - b0) - (G - W)
        res0 += (r == 0); res1 += (abs(r) * 100 <= b0)
        net[k] = (b0 - b1) * 100 > 7 * b0; wr[k] = W * 100 > 7 * b0
    print('장부 식(새=옛+증가−제적) 딱 맞음', res0, '옛 장서의 1% 안', res1)
    for t in (3, 5, 7, 10, 20):
        print(f'제적 > 옛 장서의 {t}%:', sum(Bn[k]['W'] * 100 > t * A[k]['B'] for k in ks), '| 순감 >', sum((A[k]['B'] - Bn[k]['B']) * 100 > t * A[k]['B'] for k in ks))
    print('제적 0 인 관', sum(Bn[k]['W'] == 0 for k in ks))
    a = sum(net[k] and wr[k] for k in ks); b = sum(net[k] and not wr[k] for k in ks); c = sum(wr[k] and not net[k] for k in ks)
    print('순감>7% & 제적>7%', a, '| 순감>7% 제적≤7%', b, '| 제적>7% 순감≤7%', c)
    # 다른 분모: 새 장서 + 제적(=제적 전 장서)
    print('제적 > (새 장서+제적)의 7%:', sum(Bn[k]['W'] * 100 > 7 * (Bn[k]['B'] + Bn[k]['W']) for k in ks))
    return ks, net, wr
k1 = pair(2023, 2024); k2 = pair(2024, 2025)
both = set(k1[0]) & set(k2[0])
print('두 해 다 이은 관', len(both), '두 해 모두 제적>7%', sum(k1[2][k] and k2[2][k] for k in both), '한 해라도', sum(k1[2][k] or k2[2][k] for k in both))
# 총람 맞대기: 시군구 파일 이름 대신 값으로 — 같은 해 총람 인쇄 도서 수가 통계의 도서 합계와 같은 줄 수
def ch(p): return [r for r in csv.DictReader(open(p, encoding='utf-8-sig'))]
for y, p in ((2023, CH_OLD), (2024, CH_NEW)):
    rows = ch(p); cv = collections.Counter(int(float(r['clctnBkDataCnt'] or 0)) for r in rows)
    lv = collections.Counter(int(x['B']) for x in L[y].values())
    lv_prev = collections.Counter(int(x['B']) for x in L.get(y + 1, {}).values()) if y + 1 in L else None
    m = sum(min(cv[v], lv[v]) for v in cv if v > 0)
    print(f'총람 {y}년 실적 판 {len(rows)}줄 가운데 같은 해 통계의 도서 합계와 값이 같은 줄', m, '| 총람 합', sum(v * c for v, c in cv.items()), '통계 합', int(sum(x['B'] for x in L[y].values())))
    if lv_prev: print('   한 해 뒤 통계 값과 같은 줄', sum(min(cv[v], lv_prev[v]) for v in cv if v > 0))
# --- 총람에서 7% 넘게 준 관(C069-01)을 통계와 값으로 잇기: (옛 도서, 새 도서) 짝이 통계의 (2023, 2024) 짝과 같고 양쪽에서 하나뿐인 것
def idc(rows): return collections.Counter(r['instId'].strip() for r in rows)
o, nw = ch(CH_OLD), ch(CH_NEW); co, cn = idc(o), idc(nw)
O = {r['instId'].strip(): int(float(r['clctnBkDataCnt'] or 0)) for r in o}; N = {r['instId'].strip(): int(float(r['clctnBkDataCnt'] or 0)) for r in nw}
link = [i for i in co if i and co[i] == 1 and cn.get(i, 0) == 1 and O[i] > 0 and N[i] > 0]
cp = collections.Counter((O[i], N[i]) for i in link)
lp = collections.defaultdict(list)
for k in L[2023]:
    if k in L[2024]: lp[(int(L[2023][k]['B']), int(L[2024][k]['B']))].append(k)
m = {i: lp[(O[i], N[i])][0] for i in link if cp[(O[i], N[i])] == 1 and len(lp.get((O[i], N[i]), [])) == 1}
big = [i for i in link if (O[i] - N[i]) * 100 > 7 * O[i]]
bm = [i for i in big if i in m]
print('총람 이은 관', len(link), '통계와 값으로 이어진 관', len(m), '| 7% 넘게 준 관', len(big), '그중 이어진 관', len(bm))
W = lambda i: L[2024][m[i]]['W']
print(' 그중 제적 > 옛 7%', sum(W(i) * 100 > 7 * O[i] for i in bm), '제적이 순감보다 작음', sum(W(i) < O[i] - N[i] for i in bm), '제적 0', sum(W(i) == 0 for i in bm))
rest = [i for i in m if i not in big]
print('7% 안 넘게 준(또는 는) 이어진 관', len(rest), '그중 제적 > 옛 7%', sum(W(i) * 100 > 7 * O[i] for i in rest))
