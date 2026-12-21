"""P035 gpt 0505 '다름' 가리기: C035-06 합계의 반올림 순서, C035-07 배정 단계의 갈린 1건.
쓰는 법: GOVLIB=<gov-lib-data> CSTD=<culture-standard> python3 code/P035_갈린1건.py <works.csv> <출력 폴더>
1) 합계: 원 단위로 다 더한 뒤 한 번 반올림한 값과, 연도마다 0.1억으로 반올림해 더한 값을 나란히 낸다.
2) 배정: C035-07 규칙(본판)과, 문장만 읽으면 다르게 만들 수 있는 핵심 이름·흔한 이름 규칙(변형)을 돌려
   ④ 수·미배정 수·지역 집계와, 본판과 달라지는 사업을 보인다.
3) 출력: P035_배정단계.csv (계약번호·단계 두 판·시도·시군구). 묶인 사업(장기·계속비)은 계약번호를 ; 로 잇는다. 업체 칸은 읽지 않는다.
"""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import P035_공사계약 as pc, P035_시군구 as sg
import pandas as pd

s = sg.std_public()
s['raw'] = s.LBRRY_NM
s['nm'] = s.LBRRY_NM.str.replace(r'\s', '', regex=True)
b = pd.read_csv(os.path.join(sg.G, 'data/building/library_building.csv'), encoding='utf-8-sig', dtype=str)
b['y'] = pd.to_numeric(b['사용승인연도'], errors='coerce')
pairs = {(a, g) for a, g in set(zip(s.시도, s.시군구)) | set(zip(b.시도, b.시군구)) | sg.all_sigungu() if g not in sg.SIDO and g not in sg.SIDO_X}
find = sg.build_finder(pairs)
w = pc.load(sys.argv[1]); c = pc.classify(pc.contracts(w))


def core(r, base=True, rep=False):
    n = re.sub(r'\s', '', r.LBRRY_NM)
    full = [k for k, v in sg.SIDO.items() if v == r['시도']] + list(sg.SIDO_X)
    heads = sorted(set(full + [r['시도'], re.sub('(특별|광역)시$', '', full[0]) if full else r['시도']]), key=len, reverse=True)
    while True:
        old = n
        for h in heads:
            if n.startswith(h): n = n[len(h):]; break
        n = re.sub('^교육청', '', n)
        g = r['시군구']
        for h in [g] + ([re.sub('(시|군|구)$', '', g)] if base else []):
            if len(h) >= 2 and n.startswith(h): n = n[len(h):]; break
        n = re.sub('^(광역시립|특별시립|시립|구립|군립|도립|립)', '', n)
        if not rep or n == old: return n


def assign(p, base=True, rep=False, gen=('full', 'core'), dedouble=False, region='시도'):
    k1 = s[['시도', '시군구', 'nm']].rename(columns={'nm': 'k'})
    k2 = s[['시도', '시군구']].assign(k=s.apply(core, axis=1, base=base, rep=rep))
    if dedouble:  # 같은 이름이 두 번 이어 적힌 줄을 한 번으로
        k1['k'] = k1.k.str.replace(r'^(.{4,})\1$', r'\1', regex=True)
    if 'full' in gen: k1 = k1[~k1.k.isin(sg.GENERIC)]
    if 'core' in gen: k2 = k2[~k2.k.isin(sg.GENERIC)]
    ks = pd.concat([k1, k2]).drop_duplicates(); ks = ks[ks.k.str.len() >= 4]
    K = {}
    for a, g, k in ks.itertuples(index=False): K.setdefault(k, set()).add((a, g))
    out = []
    for r in p.itertuples():
        tx = [r.수요기관, r.계약기관, r.공사명]; hit = None
        for i, t in enumerate(tx, 1):
            f = find(t)
            if f: hit = (i, *f, ''); break
        if not hit:
            nm = str(r.공사명).replace(' ', ''); sd = sg.sido_in(' '.join(map(str, tx))); L = []
            for k, v in K.items():
                if k in nm:
                    v2 = {x for x in v if not sd or x[0] in sd}
                    if len(v2) == 1: L.append((len(k), k, next(iter(v2))))
            if L: m = max(L); hit = (4, *m[2], m[1])
        out.append(hit or (5, '', '', ''))
    return pd.DataFrame(out, columns=['단계', '시도', '시군구', '걸린이름'], index=p.index)


bb = b.groupby(['시도', '시군구']).y.agg(붙음='size', 옛=lambda x: int((x <= 1996).sum()))


def region(p, a):
    have = set(map(tuple, a[a.단계 < 5][['시도', '시군구']].values))
    o = bb[bb.옛 >= 1]; z = o[[i not in have for i in o.index]]; n = bb[bb.옛 == 0]
    return len(z), int(z.옛.sum()), sum(i not in have for i in n.index)


def main():
    P = {}
    for pan in ('엄격', '넓은'):
        st = c[c.공공 & c[pan] & ~c.새로]; y = st.groupby('연도').thtmCntrctAmt.sum() / 1e8; tot = int(st.thtmCntrctAmt.sum())
        print(pan, f'계약 {len(st)} 원 합 {tot:,} → 끝에서 한 번 반올림 {tot/1e8:,.1f}억 | 연도마다 반올림해 더함 {y.round(1).sum():,.1f}억')
        st = st.assign(계약번호=st.ctrtNo); pr = pc.projects(st).reset_index()
        lt = st.lngtrmCtnuDivNm.isin(['장기', '계속비'])
        st['사업키'] = st.ctrtNo.where(~lt, 'L|' + st.cntrctInsttNm.fillna('') + '|' + st.cnstwkNm.fillna(''))
        pr['계약번호'] = pr.사업키.map(st.groupby('사업키').ctrtNo.apply(lambda x: ';'.join(sorted(x)))); P[pan] = pr
    p = P['엄격'][P['엄격'].규모 >= 5e8].reset_index(drop=True)
    base = assign(p)
    V = {'본판': {}, '흔한이름 빼기를 전체이름에만': dict(gen=('full',)), '흔한이름 빼기를 핵심이름에만': dict(gen=('core',)), '흔한이름 안 뺌': dict(gen=()),
         "시군구 이름은 '시군구 전체'만 뗌": dict(base=False), '떼기를 되풀이': dict(rep=True), '두 번 적힌 이름 한 번으로': dict(dedouble=True),
         '시군구 전체만+흔한 전체에만': dict(base=False, gen=('full',)), '시군구 전체만+되풀이': dict(base=False, rep=True)}
    for k, v in V.items():
        a = assign(p, **v); d = (a[['단계', '시도', '시군구']] != base[['단계', '시도', '시군구']]).any(axis=1)
        print(f'\n[{k}]', a.단계.value_counts().sort_index().to_dict(), '0건·옛관·견줌0건', region(p, a))
        for i in p.index[d]: print('   ', p.계약번호[i], p.공사명[i], '|', tuple(base.loc[i]), '→', tuple(a.loc[i]))
    for t, pan, th in (('넓은5억', '넓은', 5e8), ('엄격10억', '엄격', 1e9), ('엄격3억', '엄격', 3e8)):
        q = P[pan][P[pan].규모 >= th].reset_index(drop=True); print(t, region(q, assign(q)), '두번이름판', region(q, assign(q, dedouble=True)))
    if len(sys.argv) > 2:
        n = assign(p, dedouble=True)
        o = pd.DataFrame({'계약번호': p.계약번호, '단계_C035-07': base.단계, '단계_C035-10': n.단계, '시도': n.시도, '시군구': n.시군구})
        o.sort_values(['단계_C035-10', '계약번호']).to_csv(os.path.join(sys.argv[2], 'P035_배정단계.csv'), index=False, encoding='utf-8')
    # 겹친 줄: 같은 (계약번호, 변경차수) 가 두 줄 이상인 쌍을 등록일(rgstDt) 연도로 나눔
    g = w.assign(y=w.rgstDt.str[:4].astype(int)).groupby(['ctrtNo', 'chg']).agg(n=('y', 'size'), lo=('y', 'min'), hi=('y', 'max')); g = g[g.n > 1]
    print('겹친 쌍', len(g), '남는 줄', int((g.n - 1).sum()), '| 등록 2025 전과 2025 이후가 함께', int(((g.lo < 2025) & (g.hi >= 2025)).sum()),
          '| 모두 2025 이후', int((g.lo >= 2025).sum()), '(모두 2026', int((g.lo >= 2026).sum()), ') | 모두 2025 전', int((g.hi < 2025).sum()))
    ch = w.groupby('ctrtNo').chg.nunique(); print('변경차수가 둘 이상인 계약', int((ch > 1).sum()), '| 날짜 범위', [(k, w[k].min(), w[k].max()) for k in ('cntrctDate', 'cntrctCnclsDate')])
    print(s[s.nm.str.contains('충청북도교육도서관')][['raw', '시군구']].values.tolist())


main()
