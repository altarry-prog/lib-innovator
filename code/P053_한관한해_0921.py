"""P053 둘째 바퀴 — 밤에 여는 용역의 한 관·한 해 값. 규칙은 lab/board/P053/본추정_정의.md
쓰는 법: python3 code/P053_한관한해_0921.py [이름|금액]  ('이름'은 금액 칸을 읽지 않음). 업체 칸(corpList)은 읽지 않는다."""
import glob, os, re, sys
import pandas as pd
D = os.environ.get('GLD', '/home/claude/gov-lib-data') + '/data/g2b_culture/'
C = ['cntrctNm', 'cntrctInsttNm', 'dminsttList', 'cntrctDtlInfoUrl', 'wbgnDate', 'thtmScmpltDate', 'rgstDt']
SCHOOL = r'학교|대학|유치원'
OUT = r'버스|공연장|산책|강사|공사|설계|실태조사|콜센터|행사|프로그램|무인경비|기계경비|야간경비|야간인력경비|야간방호|야간당직|당직|숙직'
NIGHT = r'야간|심야|저녁|24시간|개관시간|개관연장|연장개관|연장운영|시간연장'
OPEN = r'개관|열람실|자료실|운영|이용서비스'
HOLI, HOLI2 = r'주말|휴일', r'개관|자료실|이용서비스|운영|안전요원|주말용역'
NEAR = r'야간|연장|주말|휴일|자료실|열람실|인력|안내|경비'


def kind(r):
    n = r['이름']
    if re.search(SCHOOL, n + '|' + r.cntrctInsttNm + '|' + r['수요']) or re.search(OUT, n): return '뺌'
    if re.search(HOLI, n) and re.search(HOLI2, n): return '휴일'
    if re.search(NIGHT, n): return '밤' if re.search(OPEN, n) else '밤_모름'
    if '자료실' in n and '운영' in n: return '자료실운영'
    return '뺌'


def libs(n):
    m = re.search(r'외(\d+)개소', n)
    if m: return int(m[1]) + 1
    m = re.search(r'\(([^)]*,[^)]*)\)', n)
    if m: return len(m[1].split(','))
    names = re.findall(r'([가-힣]+)도서관', n)
    return 1 if any(not re.search(r'(시립|군립|구립|공공)$', re.sub(r'^년도?', '', x)) for x in names) else None


def place(r):
    m = re.search(r'(삼척|순천|군산|장성|금천|청송|대구|국립중앙)', r.cntrctInsttNm + r['수요'])
    return m[1] if m else r.cntrctInsttNm


def main():
    money = len(sys.argv) > 1 and sys.argv[1] == '금액'
    cols = C + (['thtmCntrctAmt'] if money else [])
    d = pd.concat([pd.read_csv(f, dtype=str, encoding='utf-8-sig', usecols=cols) for f in sorted(glob.glob(D + 'contract*.csv'))], ignore_index=True)
    d[C] = d[C].fillna('')
    d['수요'] = d.dminsttList.str.extract(r'^\[\d+\^[^\^]*\^([^\^]*)')[0].fillna('')
    d = d[(d.cntrctNm + '|' + d.cntrctInsttNm + '|' + d['수요']).str.contains('도서관')].copy()
    u = d.cntrctDtlInfoUrl
    d['no'], d['chg'] = u.str.extract(r'ctrtNo=([^&]+)')[0], pd.to_numeric(u.str.extract(r'ctrtChgOrd=([^&]+)')[0], errors='coerce')
    d['이름'] = d.cntrctNm.str.replace(r'\s', '', regex=True)
    d = d.sort_values(['no', 'chg', 'rgstDt'], kind='stable')
    f = d.groupby('no').tail(1)
    f = f.sort_values('rgstDt', kind='stable').drop_duplicates(['cntrctInsttNm', '이름', 'wbgnDate'], keep='last').copy()
    f['부류'] = f.apply(kind, axis=1)
    print('줄', len(d), '계약번호', d.no.nunique(), '겹침 뺀 계약', len(f)); print(f['부류'].value_counts().to_string())

    def fix(x):
        s, e = pd.to_datetime(x.wbgnDate, errors='coerce'), pd.to_datetime(x.thtmScmpltDate, errors='coerce')
        return x.assign(날수=(e - s).dt.days + 1, 관=x['이름'].map(libs), 시군=x.apply(place, axis=1), 섞임=x['이름'].str.contains('시설관리|청소'))
    g = fix(f[f['부류'].isin(['밤', '밤_모름'])])
    n = g[g['부류'] == '밤']
    a = n[n['섞임']]; b = n[~n['섞임'] & ~n['날수'].between(300, 400)]; c = n[~n['섞임'] & n['날수'].between(300, 400) & n['관'].isna()]
    m = n[~n['섞임'] & n['날수'].between(300, 400) & n['관'].notna()].copy()
    print('밤', len(n), '| 시설관리 섞임', len(a), '| 기간 안 맞음·빈칸', len(b), '| 관 수 모름', len(c), '| 남음', len(m), '시군', m['시군'].value_counts().to_dict())
    m['묶음'] = m['시군'] + ':' + m['이름'].str.replace(r'^20\d\d년도?', '', regex=True).str.extract(r'((?:삼산|신대|원덕|도계|금강|삼계|중앙)도서관)')[0]
    print('관 묶음', m['묶음'].nunique(), '관', int(m.drop_duplicates('묶음')['관'].sum()))
    ov = 0
    for _, x in m.groupby('묶음'):
        x = x.sort_values('wbgnDate'); ov += int((x.wbgnDate.values[1:] <= x.thtmScmpltDate.values[:-1]).sum())
    print('0이어야: 겹친 기간 쌍', ov)
    if not money:
        for r in g.sort_values(['부류', '시군', 'wbgnDate']).itertuples(): print(r.부류, '|', r.시군, '|', r.이름, '|', r.날수, r.관, r.섞임, r.chg)
        for k in ['휴일', '자료실운영']:
            for r in f[f['부류'] == k].itertuples(): print(k, '|', r.cntrctInsttNm[-14:], '|', r.이름)
        q = f[f['부류'].eq('뺌') & f['이름'].str.contains(NEAR) & ~f['이름'].str.contains('무인경비|기계경비')]
        print('가까운 낱말 못', len(q))
        for r in q.sort_values('no').sample(30, random_state=20261222).itertuples(): print('표본', '|', r.cntrctInsttNm[-16:], '|', r.이름)
        return

    def one(x): return pd.to_numeric(x.thtmCntrctAmt) * 365 / x['날수'] / x['관']
    def show(t, v): print(t, 'n', len(v), '최소/Q1/중앙/Q3/최대', [round(q) for q in v.quantile([0, .25, .5, .75, 1])])
    m['값'] = one(m); show('본 추정', m['값'])
    print(m.groupby('묶음')['값'].agg(['size', 'min', 'max']).round(0).to_string())
    first = d.groupby('no').head(1); first = fix(first[first.no.isin(m.no)])
    ok = first[first['날수'].between(300, 400)]
    show('① 첫 차수', one(ok)); x = m.set_index('no')['값']; y = one(ok).set_axis(ok.no); r = (x / y - 1).dropna()
    print('   금액 바뀐 계약', int((r.abs() > 1e-9).sum()), '바뀐 폭', r.min(), r.max())
    show('② 묶음마다 최신', m.sort_values('wbgnDate').groupby('묶음').tail(1)['값'])
    w = g[g['날수'].between(300, 400) & g['관'].notna()].copy(); show('③ 넓은 판 시군 %d' % w['시군'].nunique(), one(w)); print(w['시군'].value_counts().to_dict())
    s = c.assign(값=pd.to_numeric(c.thtmCntrctAmt) * 365 / c['날수']); show('참고: 관 수 모름(묶음 전체 값)', s['값'])


if __name__ == '__main__': main()
