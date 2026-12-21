"""P035 둘째 바퀴 — 시군구 단위로 올리기: 30년 넘은 공공도서관 × 큰 고쳐 짓기 공사
쓰는 법: GOVLIB=<gov-lib-data> CSTD=<culture-standard> [PAN=엄격|넓은] [TH=5e8] python3 code/P035_시군구.py <works.csv> [<출력 폴더>]
(works.csv 는 `git -C <gov-lib-data> show HEAD:data/g2b_culture/works.csv > works.csv`)
업체 칸(corpList)은 읽지 않는다. 공사 거르기는 code/P035_공사계약.py 규칙 그대로(엄격판·공공·새로 짓기 뺌).

규칙(문장)
A. 시군구 단위 = 시·군·자치구(일반구는 그 시로 올림: '수원시 장안구' → 수원시). 시도는 짧은 이름(서울·경기 …).
   표준데이터 '전남광주통합특별시' 는 시군구 이름으로 광주(자치구 5개)·전남(나머지)을 가른다.
B. 건물 쪽(시군구마다): gov-lib-data data/building/library_building.csv 의 (시도, 시군구) 줄 수 = 대장 붙은 관,
   사용승인연도 <= 1996 인 줄 수 = 30년 넘은 관(넓은판, C035-01 과 같음).
   표준데이터(culture-standard data/lbrry/latest.csv.gz, LBRRY_SE=공공도서관) 줄 수 = 공공도서관 수(분모 참고).
C. 공사 쪽: P035_공사계약.py 엄격판 공공 고쳐 짓기 사업(사업 연도 2016~2026, 2026 은 12-20 수집분까지) 중
   사업 규모(총계약액 최댓값) >= 5억 원. 시군구 뽑기 — 아래 순서로 처음 걸린 것:
   1) 수요기관 이름, 2) 계약기관 이름, 3) 공사명 — 각 글에서 시군구 전체 이름(예 '부천시','강남구','고성군')이
      앞에 한글이 붙지 않은 채 나오는 것을 찾는다. 같은 이름이 여러 시도에 있으면(중구·동구·서구·남구·북구·강서구·고성군)
      같은 글 속 시도 이름(서울특별시·경기도·강원도/강원특별자치도 등, 교육청 이름 속 포함)으로 가른다; 가르지 못하면 다음 글로.
      한 글에 여럿이면 가장 앞(왼쪽)에 나온 것.
   4) 그래도 없으면 공사명 속 도서관 이름: 표준데이터 공공도서관 이름(빈칸 뺀 것) 또는 핵심 이름(core_name: 앞의 시도·교육청·
      시군구·시립 따위를 뗀 것), 4글자 이상이 공사명(빈칸 뺀 것)에 들면 그 도서관의 시군구. 세 글(수요기관·계약기관·공사명)
      속에 시도 전체 이름이 있으면 그 시도 안에서 한 시군구에만 있는 이름만, 없으면 전국에서 한 시군구에만 있는 이름만.
      여럿 걸리면 가장 긴 이름.
   시군구 이름 목록 = 표준데이터 공공도서관 + building + gov-lib-data data/unified/by_sigungu.csv(코드 5자리·끝 0·시/군/구로 끝남).
   5) 못 뽑음 — 비율을 따로 보인다.
D. '30년 넘은 관이 있는데 큰 공사 0건' = B 의 30년 넘은 관 >= 1 이고 C 의 5억+ 사업 0건인 시군구.
   이것은 "나라장터 공사명에 '도서관'이 든 5억 원 이상 고쳐 짓기 계약이 이 자료에 안 보인다"는 뜻이다(평가 아님).
"""
import os, sys, re
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
pc = importlib.import_module('P035_공사계약')

G = os.environ.get('GOVLIB', '../gov-lib-data')
CS = os.environ.get('CSTD', '../culture-standard')
SIDO = {'서울특별시': '서울', '부산광역시': '부산', '대구광역시': '대구', '인천광역시': '인천', '광주광역시': '광주',
        '대전광역시': '대전', '울산광역시': '울산', '세종특별자치시': '세종', '경기도': '경기', '강원도': '강원',
        '강원특별자치도': '강원', '충청북도': '충북', '충청남도': '충남', '전라북도': '전북', '전북특별자치도': '전북',
        '전라남도': '전남', '경상북도': '경북', '경상남도': '경남', '제주특별자치도': '제주'}
SIDO_X = {'전남광주통합특별시': {'광주', '전남'}}
# 흔한 이름은 핵심 이름으로 쓰지 않는다
GENERIC = {'공공도서관', '중앙도서관', '어린이도서관', '시립도서관', '군립도서관', '구립도서관', '도립도서관', '교육도서관',
           '영어도서관', '기적의도서관', '대표도서관', '평생학습관', '작은도서관', '공립도서관', '청소년도서관', '시민도서관'}
GWANGJU_GU = {'동구', '서구', '남구', '북구', '광산구'}


def std_public():
    s = pd.read_csv(os.path.join(CS, 'data/lbrry/latest.csv.gz'), dtype=str)
    s = s[s.LBRRY_SE == '공공도서관'].copy()
    s['시군구'] = s.SIGNGU_NM.fillna('').str.split().str[0]
    def sd(r):
        if r.CTPRVN_NM == '전남광주통합특별시':
            return '광주' if r['시군구'] in GWANGJU_GU else '전남'
        return SIDO.get(r.CTPRVN_NM, r.CTPRVN_NM)
    s['시도'] = s.apply(sd, axis=1)
    s.loc[s['시도'] == '세종', '시군구'] = '세종시'
    return s


def sido_in(t):
    r = {v for k, v in SIDO.items() if k in t}
    for k, v in SIDO_X.items():
        if k in t: r |= v
    return r


def all_sigungu():
    """gov-lib-data data/unified/by_sigungu.csv 에서 시군구코드 5자리·끝자리 0(일반구 뺌)·이름이 시/군/구로 끝나는 (시도, 시군구)."""
    u = pd.read_csv(os.path.join(G, 'data/unified/by_sigungu.csv'), dtype=str, usecols=['시도', '시군구', '시군구코드']).drop_duplicates()
    u = u[u['시군구코드'].fillna('').str.fullmatch(r'\d{4}0') & u['시군구'].fillna('').str.fullmatch(r'[가-힣]+(시|군|구)')]
    out = set()
    for a, g in zip(u['시도'], u['시군구']):
        if a in SIDO_X:
            out.add(('광주' if g in GWANGJU_GU else '전남', g))
        elif a in SIDO:
            out.add((SIDO[a], g))
    out.add(('세종', '세종시'))
    return {(a, g) for a, g in out if g not in SIDO and g not in SIDO_X}  # '서울특별시' 같은 시도 이름은 뺌


def build_finder(pairs):
    names = sorted({n for _, n in pairs if n}, key=len, reverse=True)
    by = {}
    for sd, n in pairs:
        by.setdefault(n, set()).add(sd)
    rx = re.compile(r'(?<![가-힣])(' + '|'.join(map(re.escape, names)) + ')')
    def find(t):
        if not isinstance(t, str) or not t:
            return None
        sds = sido_in(t)
        for m in rx.finditer(t):
            n = m.group(1); c = by[n]
            if len(c) == 1:
                sd = next(iter(c))
                if not sds or sd in sds:
                    return (sd, n)
            else:
                k = c & sds
                if len(k) == 1:
                    return (next(iter(k)), n)
        return None
    return find


def core_name(r):
    """도서관 핵심 이름: 빈칸을 빼고, 앞의 시도 이름(전체·짧은·'광역시' 뗀 것)·'교육청'·시군구 이름(끝 시/군/구 있거나 없거나)과
    바로 뒤 '시립|구립|군립|도립|립'을 차례로 뗀다. 예 '대구광역시립동부도서관'→'동부도서관', '울산동부도서관'→'동부도서관',
    '경상북도교육청상주도서관'→'상주도서관'."""
    n = re.sub(r'\s', '', r.LBRRY_NM)
    full = [k for k, v in SIDO.items() if v == r['시도']] + list(SIDO_X)
    heads = full + [r['시도'], re.sub('(특별|광역)시$', '', full[0]) if full else r['시도']]
    for h in sorted(set(heads), key=len, reverse=True):
        if n.startswith(h): n = n[len(h):]; break
    n = re.sub('^교육청', '', n)
    g = r['시군구']; base = re.sub('(시|군|구)$', '', g)
    for h in [g, base]:
        if len(h) >= 2 and n.startswith(h): n = n[len(h):]; break
    n = re.sub('^(광역시립|특별시립|시립|구립|군립|도립|립)', '', n)
    return n


def main():
    s = std_public()
    b = pd.read_csv(os.path.join(G, 'data/building/library_building.csv'), encoding='utf-8-sig', dtype=str)
    b['y'] = pd.to_numeric(b['사용승인연도'], errors='coerce')
    pairs = set(zip(s['시도'], s['시군구'])) | set(zip(b['시도'], b['시군구'])) | all_sigungu()
    pairs = {(a, g) for a, g in pairs if g not in SIDO and g not in SIDO_X}
    print('시군구 이름 목록', len(pairs))
    find = build_finder(pairs)
    s['nm'] = s.LBRRY_NM.str.replace(r'\s', '', regex=True)
    s['핵심'] = s.apply(core_name, axis=1)
    keys = pd.concat([s[['시도', '시군구', 'nm']].rename(columns={'nm': 'k'}),
                      s[['시도', '시군구', '핵심']].rename(columns={'핵심': 'k'})]).drop_duplicates()
    keys = keys[(keys.k.str.len() >= 4) & ~keys.k.isin(GENERIC)]
    def uq_by(sds):  # 이름(전체 또는 핵심)이 범위(글 속 시도, 없으면 전국) 안에서 한 시군구에만 있으면 씀
        d = keys if not sds else keys[keys['시도'].isin(sds)]
        n = d.groupby('k').apply(lambda x: len(set(zip(x['시도'], x['시군구']))), include_groups=False)
        d = d[d.k.map(n) == 1]
        return d.sort_values('k', key=lambda x: x.str.len(), ascending=False)
    uq_cache = {}

    w = pc.load(sys.argv[1])
    c = pc.classify(pc.contracts(w))
    PAN = os.environ.get('PAN', '엄격'); TH = float(os.environ.get('TH', '5e8'))
    print('판', PAN, '문턱', TH)
    st = c[c.공공 & c[PAN] & ~c.새로]
    p = pc.projects(st).reset_index()
    p = p[(p.연도 >= 2016) & (p.연도 <= 2026)]
    def where(r):
        for i, t in enumerate([r['수요기관'], r['계약기관'], r['공사명']], 1):
            f = find(t)
            if f: return pd.Series({'시도': f[0], '시군구': f[1], '뽑은길': i})
        nm = str(r['공사명']).replace(' ', '')
        sds = sido_in(f"{r['수요기관']} {r['계약기관']} {r['공사명']}")
        kk = tuple(sorted(sds))
        if kk not in uq_cache: uq_cache[kk] = uq_by(sds)
        for _, u in uq_cache[kk].iterrows():
            if u.k in nm:
                return pd.Series({'시도': u['시도'], '시군구': u['시군구'], '뽑은길': 4})
        return pd.Series({'시도': '', '시군구': '', '뽑은길': 5})
    big = p[p.규모 >= TH].copy()
    big = pd.concat([big, big.apply(where, axis=1)], axis=1)
    print('5억+ 사업', len(big), '뽑은 길:', big.뽑은길.value_counts().sort_index().to_dict(),
          f'못 뽑음 {(big.뽑은길 == 5).mean()*100:.1f}%')

    # 시군구 표
    sg = s.groupby(['시도', '시군구']).size().rename('공공도서관').to_frame()
    bb = b.groupby(['시도', '시군구']).agg(대장붙음=('이름', 'size'), 삼십년이상=('y', lambda x: int((x <= 1996).sum())))
    pj = big[big.뽑은길 < 5].groupby(['시도', '시군구']).agg(큰공사=('규모', 'size'), 큰공사_총계약액_억=('규모', lambda x: round(x.sum() / 1e8, 1)))
    t = sg.join(bb, how='outer').join(pj, how='outer').fillna(0)
    for k in ['공공도서관', '대장붙음', '삼십년이상', '큰공사']:
        t[k] = t[k].astype(int)
    print('시군구 수(표준데이터 공공도서관 있는 곳):', int((t.공공도서관 > 0).sum()), '| 표 줄 전체', len(t))
    old = t[t.삼십년이상 >= 1]
    zero = old[old.큰공사 == 0]
    print(f'30년+ 관(대장 붙은 것 중) 있는 시군구 {len(old)}, 그중 5억+ 고쳐 짓기 0건 {len(zero)} ({len(zero)/len(old)*100:.1f}%), '
          f'그 시군구들의 30년+ 관 {zero.삼십년이상.sum()} / {old.삼십년이상.sum()}')
    noold = t[(t.대장붙음 >= 1) & (t.삼십년이상 == 0)]
    print(f'대장 붙은 관은 있으나 30년+ 0인 시군구 {len(noold)}, 그중 5억+ 0건 {(noold.큰공사 == 0).sum()} ({(noold.큰공사 == 0).mean()*100:.1f}%)')
    na = t[t.대장붙음 == 0]
    print(f'대장 붙은 관 0인 시군구 {len(na)} (나이 모름), 그중 5억+ 0건 {(na.큰공사 == 0).sum()}')
    # 30년+ 관 수별
    t['구간'] = pd.cut(t.삼십년이상, [-1, 0, 1, 2, 100], labels=['0', '1', '2', '3+'])
    print(t[t.대장붙음 >= 1].groupby('구간', observed=True).agg(시군구=('큰공사', 'size'), 큰공사0=('큰공사', lambda x: int((x == 0).sum())),
                                                          큰공사평균=('큰공사', 'mean')).round(2).to_string())
    print('30년+ 3관 이상인데 0건:', zero[zero.삼십년이상 >= 3].index.tolist())
    print('부천:', t.loc[('경기', '부천시')].to_dict())
    print('30년+ 2관 이상 시군구 중 큰공사 순서(부천 자리):')
    o2 = old[old.삼십년이상 >= 2].sort_values(['큰공사', '삼십년이상'], ascending=[True, False])
    print(len(o2), '곳 중 큰공사 0건', int((o2.큰공사 == 0).sum()), '| 부천보다 큰공사 많은 곳', int((o2.큰공사 > 3).sum()))
    if len(sys.argv) > 2:
        t.drop(columns='구간').to_csv(os.path.join(sys.argv[2], 'P035_시군구.csv'), encoding='utf-8-sig')
        big.to_csv(os.path.join(sys.argv[2], 'P035_큰공사_시군구.csv'), index=False, encoding='utf-8-sig')
    # 붙은 관 / 안 붙은 관 비교 (표준데이터 이름·시군구로 맞춤)
    b['nm'] = b['이름'].str.replace(r'\s', '', regex=True)
    key = set(zip(b['시도'], b['시군구'], b['nm']))
    s['붙음'] = [(a, g, n) in key for a, g, n in zip(s['시도'], s['시군구'], s['nm'])]
    for k in ['BULD_AR', 'BOOK_CO', 'SEAT_CO']:
        s[k] = pd.to_numeric(s[k], errors='coerce')
    s['교육청'] = s.OPER_INSTITUTION_NM.fillna('').str.contains('교육')
    s['구'] = s['시군구'].str.endswith('구'); s['군'] = s['시군구'].str.endswith('군')
    print('표준데이터 공공', len(s), '이름으로 대장과 맞춤', int(s.붙음.sum()))
    print(s.groupby('붙음').agg(관=('nm', 'size'), 면적중앙=('BULD_AR', 'median'), 장서중앙=('BOOK_CO', 'median'),
                               좌석중앙=('SEAT_CO', 'median'), 교육청비율=('교육청', 'mean'), 자치구비율=('구', 'mean'),
                               군비율=('군', 'mean')).round(3).to_string())
    r = s.groupby('시도').붙음.mean().round(2).sort_values()
    print('시도별 붙은 비율:', r.to_dict())
    # 붙은 비율과 30년+ 비율의 시도 수준 관계
    bo = b.groupby('시도').y.apply(lambda x: (x <= 1996).mean())
    print('시도 붙은비율 vs 30년+ 비율 상관(스피어만):', round(pd.concat([r, bo], axis=1).dropna().corr(method='spearman').iloc[0, 1], 2))


if __name__ == '__main__':
    main()
