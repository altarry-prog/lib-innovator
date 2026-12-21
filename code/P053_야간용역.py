"""P053 도서관 야간 용역 — gov-lib-data data/g2b_culture/contract*.csv (업체 칸 corpList 는 읽지 않는다)
쓰는 법: python3 code/P053_야간용역.py [이름|금액]   ('이름' 은 금액 칸을 읽지 않고 건수·표본만)
규칙은 lab/board/P053/2026-12-22-0721-연구원.md 0절.
"""
import sys, glob
import pandas as pd
D = '/home/claude/gov-lib-data/data/g2b_culture/'
C = ['cntrctNm', 'cntrctInsttNm', 'dminsttList', 'cntrctDtlInfoUrl', 'cntrctCnclsDate', 'wbgnDate',
     'thtmScmpltDate', 'lngtrmCtnuDivNm', 'rgstDt']
TARGET = r'야간|심야|개관시간|개관연장|연장개관|24시간|당직|숙직|무인경비'
SCHOOL = r'학교|대학|캠퍼스|유치원|교육대'
ABBR = r'[가-힣](?:초|중|고|여중|여고)(?:도서관|본관|교)'
OTHER = r'버스|공연장|산책|인문학|강사|공사|설계|감리|폐기물|실태조사|콜센터|당직실|주말|국립중앙도서관'
MACHINE = r'무인경비|기계경비|당직기계'
OPEN = r'야간개관|야간열람실|열람실야간|야간운영|개관시간|개관연장|연장개관'
GUARD = r'야간경비|야간인력경비|야간방호|야간당직|당직|숙직|야간.*경비'


def load(money):
    cols = C + (['thtmCntrctAmt', 'totCntrctAmt'] if money else [])
    d = pd.concat([pd.read_csv(f, dtype=str, encoding='utf-8-sig', usecols=cols)
                   for f in sorted(glob.glob(D + 'contract*.csv'))], ignore_index=True)
    print('전체 줄', len(d))
    d[C] = d[C].fillna('')
    d['수요'] = d.dminsttList.str.extract(r'^\[\d+\^[^\^]*\^([^\^]*)')[0].fillna('')
    d = d[(d.cntrctNm + '|' + d.cntrctInsttNm + '|' + d['수요']).str.contains('도서관')].copy()
    d['no'] = d.cntrctDtlInfoUrl.str.extract(r'ctrtNo=([^&]+)')[0]
    d['chg'] = pd.to_numeric(d.cntrctDtlInfoUrl.str.extract(r'ctrtChgOrd=([^&]+)')[0], errors='coerce')
    d['이름'] = d.cntrctNm.str.replace(r'\s', '', regex=True)
    print('도서관 줄', len(d), '계약번호', d.no.nunique())
    return d


def contracts(d):
    f = d.sort_values(['no', 'chg', 'rgstDt'], kind='stable').groupby('no').tail(1)
    f = f[f['이름'].str.contains(TARGET)]
    a = len(f)
    f = f.sort_values('rgstDt', kind='stable').drop_duplicates(['cntrctInsttNm', '이름', 'wbgnDate'], keep='last')
    print('대상 낱말 계약', a, '→ 같은 기관·이름·시작일 하나로', len(f))
    return f.sort_values('no')


def kind(r):
    n = pd.Series([r['이름']]); w = pd.Series([r['이름'] + '|' + r.cntrctInsttNm + '|' + r['수요']])
    has = lambda s, p: bool(s.str.contains(p).iloc[0])
    if has(w, SCHOOL) or has(n, ABBR) or has(n, OTHER): return '딴일'
    if has(n, MACHINE): return '②기계'
    if has(n, OPEN): return '①'
    if has(n, GUARD): return '②사람'
    return '③'


def main():
    money = len(sys.argv) > 1 and sys.argv[1] == '금액'
    f = contracts(load(money))
    f['부류'] = f.apply(kind, axis=1)
    print(f['부류'].value_counts().to_string())
    s, e = pd.to_datetime(f.wbgnDate, errors='coerce'), pd.to_datetime(f.thtmScmpltDate, errors='coerce')
    f['날수'] = (e - s).dt.days + 1
    o = f[f['부류'] == '①'].copy()
    o['이름해'] = o['이름'].str.extract(r'^(20\d\d)')[0]
    print('0이어야: 이름 해≠시작 해', int((o['이름해'].notna() & (o['이름해'] != o.wbgnDate.str[:4])).sum()), '/', int(o['이름해'].notna().sum()))
    o['섞임'] = o['이름'].str.contains('시설관리|청소')
    if not money:
        for r in f.sample(30, random_state=20261222).itertuples(): print('표본', r.부류, '|', r.cntrctNm, '|', r.cntrctInsttNm[-14:])
        for r in f[f['부류'] == '③'].itertuples(): print('③', r.cntrctNm, r.cntrctInsttNm[-14:])
        for r in o.sort_values(['cntrctInsttNm', 'wbgnDate']).itertuples():
            print('①', r.cntrctNm, '|', r.cntrctInsttNm, '|', r.wbgnDate, r.thtmScmpltDate, r.날수, r.섞임, r.lngtrmCtnuDivNm, r.chg)
        return
    o['시군'] = o.cntrctInsttNm.str.extract(r'(삼척|순천|군산|장성|금천)')[0].fillna(o.cntrctInsttNm)
    for c in ['thtmCntrctAmt', 'totCntrctAmt']: o[c] = pd.to_numeric(o[c], errors='coerce')
    o['한해'] = o.thtmCntrctAmt * 365 / o['날수']
    m = o[~o['섞임'] & o['날수'].between(300, 400)]
    q = m['한해'].quantile([0, .25, .5, .75, 1])
    print('본 추정 n', len(m), '기관 이름', m.cntrctInsttNm.nunique(), '시군', m['시군'].nunique()); print(q.round(0).to_string())
    for r in o.sort_values(['시군', 'wbgnDate', '이름']).itertuples():
        print(r.시군, '|', r.cntrctNm, '|', r.wbgnDate, r.thtmScmpltDate, r.날수, '| 이번', r.thtmCntrctAmt, '총', r.totCntrctAmt, '한해', round(r.한해) if r.한해 == r.한해 else None, '섞임' if r.섞임 else '', r.lngtrmCtnuDivNm, r.no, r.chg)
    # 곁가지(금액을 본 뒤 정함): 2026년 시작 계약의 한 관 값. '외 N개소' = N+1관, 없으면 1관
    b = m[m.wbgnDate.str[:4] == '2026'].copy()
    b['관'] = pd.to_numeric(b['이름'].str.extract(r'외(\d)개소')[0]).fillna(0) + 1
    b['한관'] = b['한해'] / b['관']
    print(b[['시군', 'cntrctNm', '관', '한관']].round(0).to_string()); print('관 합', b['관'].sum(), '범위', b['한관'].min(), b['한관'].max())
    print(m.groupby('시군')['한해'].agg(['size', 'min', 'median', 'max']).round(0).to_string())


if __name__ == '__main__':
    main()
