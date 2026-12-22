#!/usr/bin/env python3
r"""시연 — 휴관일 나눔: 시군구 이름을 주면 "어느 관을 어느 요일로 옮기고, 어떤 문서의 몇 조를 고치나"를 한 장으로 낸다.

쓰는 법 (자료 폴더: 환경변수 LAB_DATA, 없으면 /home/claude/data. 그 아래 gov-lib-data, culture-standard)
  python3 code/시연_휴관일나눔.py 한장 경기도 부천시 [--요일 월금] [--관수 N] [--빼기 관이름,관이름]   → 한 장 md 를 화면에
  python3 code/시연_휴관일나눔.py 시험 <출력 폴더>       → 시험.md 1~6절: 문제·도구 답·연구원 값
  python3 code/시연_휴관일나눔.py 몰린곳                  → 월요일 전관 휴관 30곳에 돌린 합계
  python3 code/시연_휴관일나눔.py 문서시험 <출력 폴더>   → 시험.md 7절: 문제(20곳 이름)와 도구 답을 따로

고르는 규칙(단순): 한 번에 한 관씩, (모두 쉬는 평일 수, 이웃끼리 같은 날 쉬는 쌍 수)가 가장 많이 줄어드는 옮기기를 더한다.
  같으면 옮긴 뒤 하루에 쉬는 관 수의 최댓값이 작은 것 → 요일 차례 → 이름 가나다. 더 줄지 않으면 멈춘다.
  '대신 갈 거리'는 고를 때 보지 않는다(시험의 가린 잣대). 말뜻은 출품/시연/휴관일-나눔/시험.md 2·4절.
이용 효과·인력은 보지 않는다. 문서 찾기는 글자 대조이고 법적 판정이 아니다. 원천은 모두 공개.
"""
import collections, csv, json, math, os, random, re, statistics, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ARGV, sys.argv = sys.argv[1:], sys.argv[:1]
LAB = os.environ.setdefault('LAB_DATA', '/home/claude/data')
os.environ['CULTURE_STANDARD'] = LAB + '/culture-standard'; os.environ['GOV_LIB_DATA'] = LAB + '/gov-lib-data'
from P044_둘째바퀴 import load  # noqa: E402
from P044_넷째바퀴 import dedup_D, is_edu  # noqa: E402
WD = '월화수목금'


# ---------- 관 ----------
def hav(a, b):
    p, q = math.radians(a[0]), math.radians(b[0])
    h = math.sin((q - p) / 2) ** 2 + math.cos(p) * math.cos(q) * math.sin(math.radians(b[1] - a[1]) / 2) ** 2
    return 2 * 6371 * math.asin(math.sqrt(h))


def xy(r):
    try:
        la, lo = float(r['LATITUDE']), float(r['LONGITUDE'])
    except ValueError:
        return None
    return (la, lo) if 33 <= la <= 39 and 124 <= lo <= 132 else None


def cities():
    G, no = collections.defaultdict(list), collections.Counter()
    for r in dedup_D(load())[2]:
        c, p = xy(r), r['_p']
        if c is None:
            no[r['_k']] += 1; continue
        wk = frozenset() if p['모름'] else frozenset(p['매주']) & frozenset(WD)
        part = frozenset(p['일부주'])
        mv = not is_edu(r) and not p['모름'] and not part and len(wk) == 1
        G[r['_k']].append(dict(n=r['LBRRY_NM'].strip(), xy=c, wk=wk, mv=mv, edu=is_edu(r), 모름=p['모름'], part=part, raw=r['CLOSE_DAY'], ref=r['REFERENCE_DATE'], 토일=frozenset(p['매주']) & frozenset('토일')))
    for v in G.values():
        v.sort(key=lambda x: x['n'])
    return G, no


class City:
    def __init__(s, L):
        s.L, n = L, len(L)
        s.D = [[hav(a['xy'], b['xy']) for b in L] for a in L]
        s.E = sorted({tuple(sorted((i, min((j for j in range(n) if j != i), key=lambda j: (s.D[i][j], j))))) for i in range(n)}) if n > 1 else []
        s.mv = [i for i in range(n) if L[i]['mv']]
        s.now = [x['wk'] for x in L]

    def ga(s, A): return sum(all(d in x for x in A) for d in WD)
    def na(s, A): return sum(bool(A[i] & A[j]) for i, j in s.E)

    def da(s, A):
        far, v = max(map(max, s.D)), []
        for i, x in enumerate(A):
            for d in x:
                v.append(min((s.D[i][j] for j in range(len(A)) if d not in A[j]), default=far))
        return sum(v) / len(v) if v else 0.0

    def solve(s, A, days, M):
        A, mvs, left, s.same = list(A), [], set(s.mv), []
        while len(mvs) < M:
            cur, best = (s.ga(A), s.na(A)), None
            for i in sorted(left):
                for d in days:
                    if d in A[i]: continue
                    B = A[:]; B[i] = frozenset(d)
                    k = (s.ga(B), s.na(B), max(sum(e in x for x in B) for e in WD), WD.index(d), s.L[i]['n'])
                    if best is None or k < best[0]: best = (k, i, d)
            if best is None or best[0][:2] >= cur: break
            _, i, d = best
            s.same.append([s.L[j]['n'] for j in sorted(left) if j != i and any((s.ga(B), s.na(B)) == best[0][:2] for e in days if e not in A[j] for B in [A[:j] + [frozenset(e)] + A[j + 1:]])])
            mvs.append((i, ''.join(A[i]), d)); A[i] = frozenset(d); left.discard(i)
        return A, mvs


def mode(c):
    C = collections.Counter(''.join(c.L[i]['wk']) for i in c.mv)
    return max(WD, key=lambda d: (C[d], -WD.index(d))), C


# ---------- 문서 ----------
def docs():
    import P050_조례네갈래_0921 as Q
    Q.RANGE = re.compile(r'[월화수목금토일](?:요일)?\s*(?:부터|에서|~|∼|～|-|–|∽)\s*[월화수목금토일]요일(?:\s*까지)?')  # C050-10 ①
    B = Q.B; den, _ = B.load(True); T = collections.defaultdict(list)
    for r in csv.DictReader(open(B.O + 'index.csv', encoding='utf-8-sig')):
        nm = r['자치법규명'].replace(' ', '')
        k = (B.GJ if r['광역'] in ('전라남도', '광주광역시') else r['광역'], r['기초'])
        if k not in den or r['종류'] not in ('조례', '규칙') or '도서관' not in nm or B.M.NAME_OUT.search(nm): continue
        arts = B.M.split_articles(B.M.strip_front(open(B.O + 'text/' + r['경로'] + '.md', encoding='utf-8').read()))
        T[k].append((r, arts))
    return Q, T


def find_doc(Q, V):
    """층(C050-11 차례)과 고칠 곳 [(종류, 법규명, 시행일, 주소, 조, 줄)]"""
    hit = collections.defaultdict(list)
    for r, arts in sorted(V, key=lambda x: (x[0]['종류'] != '조례', x[0]['자치법규명'])):
        kind = r['종류']; base = (kind, r['자치법규명'], r['시행일자'], r['원천주소'])
        for no, ln, _ in Q.dayhits(arts): hit['요일', kind].append(base + (no, ln))
        for no, ti, bd in arts:
            bd = Q.clean(bd)
            if '휴관' not in ti + bd: continue
            a = f'{no}({ti})'
            for ln in bd.split('\n'):
                if '휴관' not in ln and '휴관' not in ti: continue
                e = base + (a, ln.strip())
                if '별표' in ln: hit['별표', kind].append(e)
                if Q.RULE.search(ln): hit['미룸'].append(e)
                if '임시' not in ln and Q.CHIEF.search(ln): hit['장'].append(e)
            hit['낱말'].append(base + (a, ''))
    for lab, k in (('조례에 요일이 적힘', ('요일', '조례')), ('시행규칙에 요일이 적힘', ('요일', '규칙')), ('조례의 별표', ('별표', '조례')),
                   ('시행규칙의 별표', ('별표', '규칙')), ('규칙으로 정한다고만 적힘', '미룸'), ('시장·관장 등이 정함', '장'), ('휴관 낱말만 있음', '낱말')):
        if hit[k]: return lab, hit[k]
    return '휴관이라는 말이 없음', []


WAY = re.compile(r'(?:시장|군수|구청장|관장|도서관장|소장|위탁).{0,60}?(?:변경|조정|달리|따로|별도)|(?:변경|조정|달리|따로|별도).{0,60}?(?:시장|군수|구청장|관장|소장|승인)')


def ways(Q, V):
    """휴관 조에서 '장이 휴관일을 바꿀 수 있다'로 읽힐 수 있는 줄. 문을 넓게 잡은 글자 대조라 사람이 읽어야 한다."""
    o = []
    for r, arts in V:
        for no, ti, bd in arts:
            bd = Q.clean(bd)
            if '휴관' not in ti: continue
            for ln in bd.split('\n'):
                if '휴관' in ln and '임시' not in ln and '공휴일에 관한' not in ln and WAY.search(ln): o.append((r['종류'], f'{no}({ti})', ln.strip()))
    return o


HOW = {'조례에 요일이 적힘': '조례 개정(지방의회 의결)', '조례의 별표': '조례 별표 개정(지방의회 의결). 별표 속 요일은 자료에 없어 원문 확인 필요',
       '시행규칙에 요일이 적힘': '시행규칙 개정(단체장이 정함, 의회 의결은 없음)', '시행규칙의 별표': '시행규칙 별표 개정(단체장이 정함). 별표 속 요일은 자료에 없어 원문 확인 필요',
       '규칙으로 정한다고만 적힘': '시행규칙을 따로 찾아야 함(자료에서 요일을 못 찾음)', '시장·관장 등이 정함': '단체장이나 관장의 결정으로 될 수 있음. 내부 규정·고시가 있는지 확인',
       '휴관 낱말만 있음': '이 글만으로는 모름. 담당 부서 확인', '휴관이라는 말이 없음': '이 글만으로는 모름. 담당 부서 확인'}


def sigkey(k):
    from P044_휴관일풀기 import sig_key
    return sig_key({'CTPRVN_NM': k[0], 'SIGNGU_NM': k[1]})


# ---------- 한 장 ----------
def sheet(sd, sg, days=None, M=None, out=()):
    G, no = cities(); k = (sd, sg)
    if k not in G: raise SystemExit(f'{sd} {sg}: 표준데이터에서 못 찾음')
    c = City(G[k]); L = c.L; m, C = mode(c); bad = set(out) - {L[i]['n'] for i in c.mv}
    if bad: raise SystemExit(f'옮길 수 있는 관 가운데 없는 이름: {bad}')
    c.mv = [i for i in c.mv if L[i]['n'] not in out]
    days = days or ''.join(d for d in WD if d in m + '금')
    if len(days) < 2: days = '월금'
    A, mv = c.solve(c.now, days, len(c.mv) if M is None else M)
    Q, T = docs(); dk = [x for x in T if sigkey(x) == k]
    f = lambda x: '·'.join(d for d in WD if d in x) or '평일엔 안 쉼'
    row = lambda B: (c.ga(B), c.na(B), c.da(B)); a, b = row(c.now), row(A)
    o = [f'# {sg} 휴관일 나눔 한 장', '', '> 도구가 만든 **검토용 초안**이다. 시간표와 직선거리만 본 계산이며 이용 효과·인력은 보지 않았다. 권고가 아니다.', '',
         '## 1. 지금', f'- 공공도서관 {len(L)}관(좌표 있는 관). 평일에 매주 쉬는 요일: ' + ', '.join(f'{d} {n}관' for d in WD if (n := sum(d in x for x in c.now))) + f". 평일 정기휴관을 찾지 못한 관 {sum(not x for x in c.now)}관.",
         f'- 시·군·구가 요일을 옮길 수 있다고 본 관 {len(c.mv)}관. 나머지 {len(L)-len(c.mv)}관은 그대로 둔다(교육청 관 {sum(x['edu'] for x in L)}관, 그 밖에 일부 주만 쉬거나, 평일에 안 쉬거나, 이틀 넘게 쉬는 관 {len(L)-len(c.mv)-sum(x['edu'] for x in L)}관).']
    if out: o.append(f"- 사람이 뺀 관: {'·'.join(out)}(지금 요일 그대로).")
    if no[k]: o.append(f'- 좌표가 없어 뺀 관 {no[k]}관.')
    unk = sum(x['모름'] for x in L); part = sum(bool(x['part']) for x in L)
    if unk or part: o.append(f'- 휴관일을 읽지 못한 관 {unk}관, 일부 주만 쉬는 요일이 있는 관 {part}관은 그날 여는 것으로 셌다. 실제보다 좋게 나올 수 있다.')
    o += ['', f'## 2. 옮기는 안 ({"·".join(days)}요일 가운데서)']
    if mv:
        o += ['| 차례 | 관 | 지금 | 옮길 날 | 가장 가까운 관(직선, 옮긴 뒤 쉬는 날) | 이 차례에 대신 골라도 줄어드는 수가 같은 관 |', '|---|---|---|---|---|---|']
        for t, (i, x, d) in enumerate(mv, 1):
            j = min((j for j in range(len(L)) if j != i), key=lambda j: (c.D[i][j], j))
            o.append(f"| {t} | {L[i]['n']} | {x}{'(' + '·'.join(sorted(L[i]['토일'], key='토일'.index)) + '요일에도 쉼)' if L[i]['토일'] else ''} | **{d}** | {L[j]['n']} {c.D[i][j]:.1f}km ({f(A[j])}) | {'·'.join(c.same[t-1]) or '없음'} |")
        if any(L[i]['토일'] for i, _, _ in mv): o.append('\n**주말에도 쉬는 관이 들어 있다.** 평일 휴관만 옮기면 이틀 이어 쉬던 것이 끊긴다. 옮기기 어려우면 `--빼기 <관 이름>` 으로 그 관을 빼고 다시 짠다.')
        o.append('\n위에서부터 하나씩만 해도 된다. 앞 차례일수록 먼저 고른 것이다.')
        if any(min(c.D[i][j] for j in range(len(L)) if j != i) > 5 for i, _, _ in mv): o.append('\n가장 가까운 관이 5km 넘게 떨어진 관은 요일을 나눠도 실제로 대신 가기 어려울 수 있다.')
    else: o.append('이 잣대로는 한 관을 옮겨 더 나아지는 안이 없다. 지금 그대로 둔다.')
    o += ['', '| 잣대 | 지금 | 옮긴 뒤 |', '|---|---|---|', f'| 모든 관이 쉬는 평일 | {a[0]}일 | {b[0]}일 |', f'| 가장 가까운 이웃과 같은 날 쉬는 쌍 (모두 {len(c.E)}쌍) | {a[1]}쌍 | {b[1]}쌍 |',
          f'| 쉬는 날 대신 갈 가장 가까운 관까지 평균(직선) | {a[2]:.1f}km | {b[2]:.1f}km |']
    if a[0]: o.append('\n모두 쉬는 날에는 대신 갈 관이 없어, 이 도시에서 가장 먼 두 관 사이 거리로 쳤다.')
    o += ['', '## 3. 무엇을 고쳐야 하나']
    if not dk: o.append('공공도서관 조례·시행규칙을 자료에서 찾지 못했다. 담당 부서에 확인한다.')
    for x in dk:
        lab, H = find_doc(Q, T[x]); o.append(f'- 휴관 요일이 있는 곳: **{lab}** → {HOW[lab]}.'); seen = set()
        for kind, nm, dt, url, jo, ln in H:
            if (nm, jo) in seen: continue
            seen.add((nm, jo)); o.append(f'  - {"시행규칙" if kind=="규칙" else "조례"} 「{nm}」 {jo}, 시행 {dt} — [원문]({url})')
        W = ways(Q, T[x])
        if W: o.append('- **먼저 읽을 단서**: 법규를 고치지 않고도 장이 휴관일을 바꿀 수 있다는 뜻일 수 있는 글이 있다. 맞는지는 법제 부서가 판단한다.'); o += [f'  - {a} {b}: "{t[:90]}{"…" if len(t) > 90 else ""}"' for a, b, t in W[:3]]
    o += ['- 글자를 찾아 가른 것이고 법적 판정이 아니다. 고치기 전에 법제 부서가 원문을 확인한다. 별표나 내부 규정에 따로 적혀 있을 수 있다.',
          *(['- 교육청이 운영하는 관은 위 문서로 바꿀 수 없다. 교육청과 따로 의논한다.'] if any(x['edu'] for x in L) else []), '', '## 4. 고치기 전에 사람이 볼 것',
          '- [ ] 표의 지금 휴관일이 누리집과 같은가', '- [ ] 직원 쉬는 날: 월요일 휴관은 일·월 이틀 쉬는 근무와 맞물려 있을 수 있다. 다른 날로 옮기면 근무표가 바뀐다', '- [ ] 옮길 관의 용역·냉난방·행사 일정', '- [ ] 새로 쉬는 요일에 오던 단체·프로그램', '- [ ] 이용자와 직원 의견, 입법예고가 필요한지', '', '## 5. 원천',
          f"- 전국도서관표준데이터(공공데이터포털, 공공누리 1유형, 수집 {json.load(open(LAB+'/culture-standard/data/lbrry/meta.json'))['수집일']}, 관별 기준일 {min(x['ref'] for x in L)}~{max(x['ref'] for x in L)})",
          '- 자치법규(국가법령정보센터, gov-lib-data `data/ordinance/`, 수집 2026-12-21)', f'- 만든 도구: `code/시연_휴관일나눔.py 한장 {sd} {sg} --요일 {days}{' --빼기 ' + ','.join(out) if out else ''}`']
    return '\n'.join(o) + '\n'


# ---------- 시험 ----------
def exam(out):
    os.makedirs(out, exist_ok=True); G, _ = cities(); rnd = random.Random(88); prob, ans, res = {}, {}, []
    for k in sorted(G):
        c = City(G[k])
        if len(c.mv) < 4: continue
        m, C = mode(c); M = len(c.mv) - C[m]
        if M < 2: continue
        days = ''.join(d for d in WD if C[d]); oth = days.replace(m, '')
        Z = [frozenset(m) if i in c.mv else x for i, x in enumerate(c.now)]
        A, mv = c.solve(Z, days, M)
        R = []
        for _ in range(1000):
            B = Z[:]
            for i in rnd.sample(c.mv, M): B[i] = frozenset(rnd.choice(oth))
            R.append((c.ga(B), c.na(B), c.da(B)))
        order = c.mv[1::2] + c.mv[0::2]; B = Z[:]
        for t, i in enumerate(order[:M]): B[i] = frozenset(oth[t % len(oth)])
        n = ' '.join(k).strip(); v = lambda X: (c.ga(X), c.na(X), c.da(X))
        prob[n] = dict(몰린요일=m, 상한M=M, 쓰는요일=days, 옮길수있는관=[c.L[i]['n'] for i in c.mv]); ans[n] = [[c.L[i]['n'], d] for i, _, d in mv]
        res.append((n, len(c.L), len(c.mv), M, len(mv), v(c.now), v(A), tuple(statistics.median(x[q] for x in R) for q in range(3)), v(B), v(Z)))
    json.dump(prob, open(out + '/문제.json', 'w'), ensure_ascii=False, indent=1); json.dump(ans, open(out + '/도구답.json', 'w'), ensure_ascii=False, indent=1)
    with open(out + '/연구원값.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f); w.writerow(['시군구', '관', '옮길수있는관', 'M', '도구가_옮긴관'] + [f'{a}_{b}' for a in ('지금', '도구', '무작위가운데', '이름순', '모두m') for b in '가나다'])
        for r in res: w.writerow([*r[:5], *[f'{x:.4f}' if i == 2 else x for t in r[5:] for i, x in enumerate(t)]])
    N, e = len(res), 0.001; pc = lambda f: (s := sum(map(f, res)), f'{s/N:.1%}')
    print('도시', N, '· 관', sum(r[1] for r in res), '· M 합', sum(r[3] for r in res), '· 도구가 옮긴 관 합', sum(r[4] for r in res))
    print('ㄱ 가: 도구>지금', pc(lambda r: r[6][0] > r[5][0])); print('ㄴ 나: 도구<=지금', pc(lambda r: r[6][1] <= r[5][1]), '도구<지금', pc(lambda r: r[6][1] < r[5][1]))
    print('ㄷ 다: 도구<=지금', pc(lambda r: r[6][2] <= r[5][2] + e)); print('ㄹ 다: 도구<무작위', pc(lambda r: r[6][2] < r[7][2] - e)); print('ㅁ 다: 도구<이름순', pc(lambda r: r[6][2] < r[8][2] - e), '(같음', pc(lambda r: abs(r[6][2] - r[8][2]) <= e), ')')
    for i, n in ((5, '지금'), (6, '도구'), (7, '무작위'), (8, '이름순'), (9, '모두 m')): print(f'  {n}: 나 합 {sum(r[i][1] for r in res)} · 다 도시평균 {sum(r[i][2] for r in res)/N:.3f}km')


def crowd():
    """C044-08 의 월요일 전관 휴관 30곳에 월·금 두 요일로 도구를 돌린 값(합계만)."""
    G, _ = cities(); rs = []
    for r in csv.DictReader(open(HERE + '/../lab/board/P050/P050_규칙D_월요일전관휴관_층.csv', encoding='utf-8-sig')):
        c = City(G[(r['시도'], r['시군구'])]); A, mv = c.solve(c.now, '월금', len(c.mv)); one, _ = c.solve(c.now, '월금', 1)
        rs.append((r['시군구'], len(c.L), len(c.mv), c.ga(c.now), c.ga(one), c.na(c.now), len(c.E), len(mv), c.na(A)))
    print('곳', len(rs), '관', sum(x[1] for x in rs), '옮길 수 있는 관', sum(x[2] for x in rs), '| 전관 휴관 있는 곳: 지금', sum(x[3] > 0 for x in rs), '1관 뒤', sum(x[4] > 0 for x in rs),
          '| 이웃 쌍', sum(x[6] for x in rs), '같은 날: 지금', sum(x[5] for x in rs), '뒤', sum(x[8] for x in rs), '옮긴 관', sum(x[7] for x in rs), '0쌍이 된 곳', sum(x[8] == 0 for x in rs), '1관도 못 옮기는 곳', [x[0] for x in rs if not x[2]])


def docexam(out):
    os.makedirs(out, exist_ok=True); Q, T = docs(); S = random.Random(2026).sample(sorted(T), 20)
    open(out + '/문서문제.txt', 'w').write('\n'.join(' '.join(k) for k in S) + '\n')
    a = {' '.join(k): (lambda r: dict(층=r[0], 고칠곳=sorted({(x[0], x[1], x[4]) for x in r[1]})))(find_doc(Q, T[k])) for k in S}
    json.dump(a, open(out + '/문서도구답.json', 'w'), ensure_ascii=False, indent=1)
    print('장이 바꿀 수 있다는 단서로 잡힌 곳', sum(bool(ways(Q, v)) for v in T.values()), '그중 조례·규칙에 요일', sum(bool(ways(Q, v)) and '요일이 적힘' in find_doc(Q, v)[0] for v in T.values()))
    print('204곳인가', len(T), collections.Counter(find_doc(Q, v)[0] for v in T.values()))


if __name__ == '__main__':
    if len(ARGV) < 2 and ARGV != ['몰린곳']: raise SystemExit(__doc__)
    if ARGV[0] == '한장':
        op = lambda n: ARGV[ARGV.index(n) + 1] if n in ARGV else None
        print(sheet(ARGV[1], ARGV[2], op('--요일'), int(op('--관수')) if op('--관수') else None, tuple(op('--빼기').split(',')) if op('--빼기') else ()), end='')
    elif ARGV[0] == '시험': exam(ARGV[1])
    elif ARGV[0] == '몰린곳': crowd()
    elif ARGV[0] == '문서시험': docexam(ARGV[1])
