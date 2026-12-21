"""P035 넷째 바퀴 — 겹친 줄 점검(분모), 교육청·지자체 관별 '큰 공사 계약이 안 이어진' 비율, 잡는 힘 시험.
쓰는 법: GOVLIB=<gov-lib-data> CSTD=<culture-standard> python3 code/P035_관별.py <works.csv> [<눈 확인용 출력 폴더(저장소 밖)>]
업체 칸(corpList)은 읽지 않는다. 공사 거르기 = P035_공사계약.py(C035-09), 시군구 배정 = C035-10(두 번 적힌 이름 한 번으로).

겹침 규칙
- 표준데이터 공공도서관: 규칙 D(P041_중복정리_D.dedup_D) 1,452 → 1,318줄.
- 건축물대장 표: B1 같은 관 = (시도, 시군구, 이름에서 빈칸과 맨 앞 '…교육청' 을 뗀 것)이 같은 줄.
                B2 같은 건물 = (시도, 시군구, 사용승인연도, 연면적㎡)가 모두 같은 줄. 앞줄 하나만 남긴 판을 따로 낸다.
관 잇기(사업 → 도서관 하나): 세 판
  가판 = 계산 전에 적은 규칙(진행 글 2026-12-22-0821-연구원.md 0절).
  나판 = 가판 + 셋째 이름(third): 앞의 시도 이름·'교육청'만 떼고 시군구 이름은 남긴 뒤 시립|구립|군립 을 지운 이름('하동도서관'),
         거기서 '교육도서관'을 '도서관'으로 바꾼 옛 이름('옥천교육도서관'→'옥천도서관')과 끝의 '도서관'을 '공공도서관'으로 바꾼 이름(교육청 관만, '장흥공공도서관'). 교육청 관이면 세 글에 '교육'이 있을 때만,
         다른 관이면 없을 때만. 가판에서 못 이은 사업에만 쓴다(까닭: 시군구 이름을 딴 교육청 관은 핵심 이름이 '도서관' 만 남아 이어질 수 없었다).
         나판·다판은 공사명에 '분관'이 들었는데 이어진 관 이름에 '분관'이 없으면 잇지 않는다(상주도서관 화령분관 공사가 상주도서관에 붙는 틀림을 봄).
  다판 = 나판 + '계약기관이 교육지원청이고 수요기관에 도서관이 없으면 학교로 보고 뺌' 조항만 푼 판(학교 낱말 조항은 그대로).
"""
import csv, gzip, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pandas as pd
import P035_공사계약 as pc, P035_시군구 as sg
from P041_중복정리_D import dedup_D

G = sg.G
OK_HOW = ['건물 이름', '주용도']


def std(D):
    if not D:
        return sg.std_public()
    with gzip.open(os.path.join(sg.CS, 'data/lbrry/latest.csv.gz'), 'rt', encoding='utf-8-sig') as f:
        rows = dedup_D(list(csv.DictReader(f)))
    tmp = pd.DataFrame(rows)
    keep = sg.pd.read_csv
    sg.pd.read_csv = lambda *a, **k: tmp.copy()
    try:
        return sg.std_public()
    finally:
        sg.pd.read_csv = keep


def dd(x):
    return re.sub(r'^(.{4,})\1$', r'\1', re.sub(r'\s', '', x))


def building():
    b = pd.read_csv(os.path.join(G, 'data/building/library_building.csv'), encoding='utf-8-sig', dtype=str)
    b['y'] = pd.to_numeric(b['사용승인연도'], errors='coerce')
    b['LBRRY_NM'] = b['이름']; b['nm'] = b['이름'].map(dd); b['핵심'] = b.apply(sg.core_name, axis=1)
    b['소속'] = b['연결id'].str[:4].map({'L205': '교육청', 'L206': '지자체'}).fillna('그 밖')
    return b


def keyed(s):
    s = s.copy(); s['nm'] = s.LBRRY_NM.map(dd); s['핵심'] = s.apply(sg.core_name, axis=1); return s


class Assign:
    """C035-10 규칙."""
    def __init__(self, s, b):
        pr = set(zip(s.시도, s.시군구)) | set(zip(b.시도, b.시군구)) | sg.all_sigungu()
        self.find = sg.build_finder({(a, g) for a, g in pr if g not in sg.SIDO and g not in sg.SIDO_X})
        self.K = {}
        for c in ('nm', '핵심'):
            for a, g, k in zip(s.시도, s.시군구, s[c]):
                if len(k) >= 4 and k not in sg.GENERIC: self.K.setdefault(k, set()).add((a, g))

    def __call__(self, r):
        tx = [r.수요기관, r.계약기관, r.공사명]
        for i, t in enumerate(tx, 1):
            f = self.find(t)
            if f: return (i, *f)
        nm = str(r.공사명).replace(' ', ''); sd = sg.sido_in(' '.join(map(str, tx))); L = []
        for k, v in self.K.items():
            if k in nm:
                v2 = {x for x in v if not sd or x[0] in sd}
                if len(v2) == 1: L.append((len(k), k, next(iter(v2))))
        return (4, *max(L)[2]) if L else (5, '', '')


def region(a, bb):
    have = set(map(tuple, a[a.단계 < 5][['시도', '시군구']].values))
    o = bb[bb.옛 >= 1]; z = o[[i not in have for i in o.index]]; n = bb[bb.옛 == 0]
    return dict(옛관시군구=len(o), 영건=len(z), 영건의_옛관=int(z.옛.sum()), 옛관=int(o.옛.sum()), 견줌=len(n), 견줌영건=sum(i not in have for i in n.index))


class Linker:
    def __init__(self, s, b):
        self.C = {}
        cand = pd.concat([b[['시도', '시군구', 'nm', '핵심']].assign(bid=b['연결id']), s[['시도', '시군구', 'nm', '핵심']].assign(bid='')])
        for r in cand.itertuples():
            for k in {r.nm, r.핵심}:
                if len(k) >= 4: self.C.setdefault((r.시도, r.시군구), {}).setdefault(k, {}).setdefault('x', set()).add((r.bid, r.핵심))
        self.S = {}
        for (a, g), d in self.C.items():
            for k, v in d.items():
                if k not in sg.GENERIC: self.S.setdefault(a, {}).setdefault(k, set()).update((g, *x) for x in v['x'])

    @staticmethod
    def one(ids):
        """대장 관 하나로 정해지면 그 id. 대장에 없는 관이면 ''. 둘 이상이면 None."""
        bids = {i[-2] for i in ids if i[-2]}
        return None if len(bids) > 1 or len({i[-1] for i in ids}) > 1 else (next(iter(bids)) if bids else '')

    def __call__(self, r):
        cl = lambda t: re.sub(r'[\s()\[\]]', '', str(t))
        nm = cl(r.공사명); al = nm + '|' + cl(r.수요기관) + '|' + cl(r.계약기관)
        if r.단계 < 5:
            d = self.C.get((r.시도, r.시군구), {})
            H = [k for k in d if k in (nm if k in sg.GENERIC else al)]
            return self.one(d[max(H, key=lambda k: (len(k), k))]['x']) if H else None
        sd = sg.sido_in(al)
        if len(sd) != 1: return None
        d = self.S.get(next(iter(sd)), {})
        H = [k for k in d if k in al]
        if not H: return None
        ids = d[max(H, key=lambda k: (len(k), k))]
        return None if len({i[0] for i in ids}) > 1 else self.one(ids)


def third(r):
    n = r.nm; full = [k for k, v in sg.SIDO.items() if v == r.시도] + list(sg.SIDO_X)
    for h in sorted(full + [re.sub('(특별|광역)시$', '', x) for x in full], key=len, reverse=True):
        if n.startswith(h): n = n[len(h):]; break
    n = re.sub('^교육청', '', n); n = re.sub('(광역시립|시립|구립|군립)', '', n)
    m = n.replace('교육도서관', '도서관')
    return {k for k in (n, m) + ((re.sub('(?<!공공)도서관$', '공공도서관', m),) if r.소속 == '교육청' else ()) if len(k) >= 4 and k not in sg.GENERIC}


class Linker3:
    """나판의 셋째 이름. 대장 관에만."""
    def __init__(self, b):
        self.N = dict(zip(b['연결id'], b.nm))
        self.R = [(r.시도, r.시군구, r.소속 == '교육청', k, r.연결id) for r in b.itertuples() for k in third(r)]

    def __call__(self, r):
        x = self.go(r)
        return None if x and '분관' in str(r.공사명) and '분관' not in self.N[x] else x

    def go(self, r):
        if isinstance(r.bid, str): return r.bid   # 가판에서 이미 어떤 관(대장 밖 포함)에 이어짐
        cl = lambda t: re.sub(r'[\s()\[\]]', '', str(t))
        al = cl(r.공사명) + '|' + cl(r.수요기관) + '|' + cl(r.계약기관); edu = '교육' in al; sd = sg.sido_in(al)
        H = [(len(k), k, i) for a, g, e, k, i in self.R if e == edu and k in al and ((a, g) == (r.시도, r.시군구) if r.단계 < 5 else a in sd and (len(sd) == 1 or sd == {'광주', '전남'}))]
        if not H: return None
        m = max(H)[:2]; ids = {i for *x, i in H if tuple(x) == m}
        return next(iter(ids)) if len(ids) == 1 else None


def wilson(k, n, z=1.96):
    if not n: return (0, 0)
    p = k / n; d = 1 + z*z/n; c = (p + z*z/2/n)/d; h = z*((p*(1-p)/n + z*z/4/n/n)**.5)/d
    return round((c-h)*100, 1), round((c+h)*100, 1)


def main():
    b = building(); s0 = keyed(std(False)); s1 = keyed(std(True))
    print('표준데이터 공공 줄', len(s0), '→ 규칙 D', len(s1), '| 부천', (s0.시군구 == '부천시').sum(), '→', (s1.시군구 == '부천시').sum())
    print('시군구(공공도서관 있음)', s0.groupby(['시도', '시군구']).ngroups, '→', s1.groupby(['시도', '시군구']).ngroups)
    b['맨'] = b.nm.str.replace(r'^[가-힣]*?교육청(?!소속)', '', regex=True)
    b2 = b.drop_duplicates(['시도', '시군구', '사용승인연도', '연면적㎡'])
    b2 = pd.concat([b2, b[b.y.isna() & ~b.index.isin(b2.index)]]).sort_index()
    print('대장 줄', len(b), '| B1 겹침', b.duplicated(['시도', '시군구', '맨']).sum(), '| B2 겹침', len(b) - len(b2))
    for t, d in (('원본', b), ('B2', b2)):
        w = d[d.y.notna()]; e = w[w['건물 고른 방법'].isin(OK_HOW)]
        print(' ', t, '넓은', (w.y <= 1996).sum(), '/', len(w), round((w.y <= 1996).mean()*100, 1), '엄격', (e.y <= 1996).sum(), '/', len(e), round((e.y <= 1996).mean()*100, 1),
              '나이대', pd.cut(2026 - w.y, [-1, 9, 19, 29, 39, 200]).value_counts().sort_index().tolist())
    # 총람 소속과 연결id 앞 네 글자
    ch = pd.read_csv(os.path.join(G, 'data/chongram-lib/list.csv'), encoding='utf-8-sig', dtype=str)
    ch['nm'] = ch.lbrryNm.map(dd); ch['시도'] = ch.instAddr.fillna('').str.split().str[0].map(lambda x: sg.SIDO.get(x, x)); ch['시군구'] = ch.instAddr.fillna('').str.split().str[1]
    print('총람 줄', len(ch), '같은 (주소 시군구, 이름)', ch.duplicated(['시도', '시군구', 'nm']).sum())
    m = b.merge(ch.drop_duplicates(['시도', '시군구', 'nm'])[['시도', '시군구', 'nm', 'lbrryFndnMnbdNm']], on=['시도', '시군구', 'nm'], how='left')
    print(pd.crosstab(m['연결id'].str[:4], m.lbrryFndnMnbdNm.fillna('총람에 같은 이름 없음')).to_string())

    c = pc.classify(pc.contracts(pc.load(sys.argv[1])))
    pub = pc.projects(c[c.공공]).reset_index(); pub = pub[pub.연도.between(2016, 2026)]
    P = {k: pc.projects(c[c.공공 & c[k] & ~c.새로]).reset_index() for k in ('엄격', '넓은')}
    P = {k: v[v.연도.between(2016, 2026)] for k, v in P.items()}
    grid = [('엄격5억', '엄격', 5e8), ('넓은5억', '넓은', 5e8), ('엄격10억', '엄격', 1e9), ('엄격3억', '엄격', 3e8)]
    for t, s in (('원본', s0), ('규칙 D', s1)):
        A = Assign(s, b)
        for g, k, th in grid:
            p = P[k][P[k].규모 >= th].copy(); p[['단계', '시도', '시군구']] = [A(r) for r in p.itertuples()]
            for bt, d in (('대장 원본', b), ('대장 B2', b2)):
                bb = d.groupby(['시도', '시군구']).y.agg(붙음='size', 옛=lambda x: int((x <= 1996).sum()))
                print(t, g, len(p), p.단계.value_counts().sort_index().to_dict(), bt, region(p, bb))
                if g == '엄격5억':
                    n = p[p.단계 < 5].groupby(['시도', '시군구']).size(); o = bb[bb.옛 >= 2]; o = o.assign(n=n.reindex(o.index).fillna(0))
                    print('    옛 관 2+ 시군구', len(o), '0건', (o.n == 0).sum(), '3 초과', (o.n > 3).sum(), '3건', (o.n == 3).sum(), '| 부천', bb.loc[('경기', '부천시')].tolist(), n[('경기', '부천시')])

    # 관 잇기 (규칙 D)
    A = Assign(s1, b); L = Linker(s1, b); L3 = Linker3(b)
    print('나판 셋째 이름 예', sorted({k for *_, k, _ in L3.R})[:5])
    txt = c.cnstwkNm.fillna('') + '|' + c.cntrctInsttNm.fillna('') + '|' + c['수요기관']
    c['공공다'] = ~(txt.str.contains(pc.SCHOOL) | c.cnstwkNm.fillna('').str.contains(pc.SCHOOL_ABBR)) & ~c.작은
    def link(q):
        q = pc.projects(q).reset_index(); q = q[q.연도.between(2016, 2026)].copy()
        q[['단계', '시도', '시군구']] = [A(r) for r in q.itertuples()]; q['bid'] = [L(r) for r in q.itertuples()]; return q
    V = {'가': link(c[c.공공])}
    V['나'] = V['가'].copy(); V['나']['bid'] = [L3(r) for r in V['나'].itertuples()]
    V['다'] = link(c[c.공공다]); V['다']['bid'] = [L3(r) for r in V['다'].itertuples()]
    old = b[b.y <= 1996]; olds = old[old['건물 고른 방법'].isin(OK_HOW)]
    new = b[b.y.between(2018, 2025) & b['건물 고른 방법'].isin(OK_HOW)]; mid = b[b.y.between(1997, 2015)]
    def show(t, pop, q):
        ids = set(q.bid.dropna()) - {''}; o = []
        for w in ('지자체', '교육청'):
            x = pop[pop.소속 == w]; k = int((~x['연결id'].isin(ids)).sum())
            o.append(f'{w} {k}/{len(x)} = {k/len(x)*100:.1f}% {wilson(k, len(x))}')
        k = int((~pop['연결id'].isin(ids)).sum()); print(f'  [{t}] 안 이어짐:', ' | '.join(o), f'| 합(그 밖 포함) {k}/{len(pop)} = {k/len(pop)*100:.1f}%')
    for v, pub in V.items():
        n = pub.공사명.fillna(''); ST = n.str.contains(pc.STRICT); NW = n.str.contains('건립|신축|조성')
        WD = n.str.contains(pc.WIDE) & ~(n.str.contains(pc.NEW) & ~ST); N = pub[(ST | NW) & (pub.규모 >= 5e8)]
        J = {'본 엄격 5억+': pub[ST & (pub.규모 >= 5e8)], '엄격 3억+': pub[ST & (pub.규모 >= 3e8)], '엄격 10억+': pub[ST & (pub.규모 >= 1e9)],
             '넓은 5억+': pub[WD & (pub.규모 >= 5e8)], '아무 계약': pub}
        q = J['본 엄격 5억+']; print(f'== {v}판: 사업', len(pub), '본 사업', len(q), '대장 관에 이어짐', (q.bid.fillna('') != '').sum(), '대장 밖 관', (q.bid == '').sum(), '못 이음', q.bid.isna().sum())
        for t, x in J.items(): show('30년+ ' + t, old, x)
        have = set(map(tuple, q[q.단계 < 5][['시도', '시군구']].values)) | set(map(tuple, b[b['연결id'].isin(set(q.bid.dropna()))][['시도', '시군구']].values))
        og = old.groupby(['시도', '시군구']).size(); z = [i for i in og.index if i not in have]
        print('   (시군구 배정 또는 관 잇기로) 30년+ 시군구', len(og), '중 0건', len(z), '그 안 30년+ 관', og[z].sum())
        print('   본 사업 가운데 교육지원청 조항 때문에 빠졌던 사업', len(q) - len(V['가'][V['가'].공사명.fillna('').str.contains(pc.STRICT) & (V['가'].규모 >= 5e8)]))
        show('30년+ 대장 엄격판, 본', olds, q); show('30년+ B2, 본', b2[b2.y <= 1996], q); show('견줌 1997~2015 준공, 본', mid, q)
        show('잡는 힘 2018~2025, 5억+', new, N); show('잡는 힘, 아무 계약', new, pub)
        print('   부천 30년+ 이어짐', old[(old.시군구 == '부천시')]['연결id'].isin(set(q.bid.dropna())).sum(), '/', (old.시군구 == '부천시').sum())
        if len(sys.argv) > 2:
            x = pub[pub.bid.fillna('') != ''].merge(b[['연결id', '이름', 'y', '소속']], left_on='bid', right_on='연결id')
            x.to_csv(os.path.join(sys.argv[2], f'이음_{v}.csv'), index=False, encoding='utf-8-sig')
            if v == '다':  # 저장소에 올리는 명단(계약번호·이름만): 조항 때문에 빠졌던 사업, 30년+ 관에 이어진 사업
                cc = c[c['공공다']]; lt = cc.lngtrmCtnuDivNm.isin(['장기', '계속비'])
                key = cc.ctrtNo.where(~lt, 'L|' + cc.cntrctInsttNm.fillna('') + '|' + cc.cnstwkNm.fillna(''))
                num = cc.ctrtNo.groupby(key).apply(lambda s: ';'.join(sorted(s)))
                w = q.assign(계약번호=q.사업키.map(num), 규모_억=(q.규모 / 1e8).round(2))
                ga = V['가']; miss = w[~w.사업키.isin(set(ga.사업키))]
                miss[['계약번호', '연도', '공사명', '규모_억']].to_csv(os.path.join(sys.argv[2], 'P035_조항에빠졌던사업.csv'), index=False, encoding='utf-8')
                y = w.merge(old[['연결id', '이름', '소속']], left_on='bid', right_on='연결id')
                y[['계약번호', '연도', '공사명', '이름', '소속']].sort_values(['이름', '연도']).to_csv(os.path.join(sys.argv[2], 'P035_옛관_이어진사업.csv'), index=False, encoding='utf-8')
                print('   명단: 빠졌던', len(miss), miss.규모.sum(), '| 옛 관에 이어진 사업', len(y), '관', y.연결id.nunique(), '| 10억+', (q.규모 >= 1e9).sum(), '| 건축물대장 새 관', len(new))
            for t, d, y in (('옛안이어짐', old, q), ('새안이어짐', new, N)):
                d[~d['연결id'].isin(set(y.bid.dropna()))].to_csv(os.path.join(sys.argv[2], f'{t}_{v}.csv'), index=False, encoding='utf-8-sig')


if __name__ == '__main__':
    main()
