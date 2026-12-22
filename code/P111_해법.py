#!/usr/bin/env python3
"""P111 유찰 미리 알림 — 해법. 방 폴더(익히는몫.csv·시험몫.csv)만 읽는다.

  python3 -I code/P111_해법.py 답 <방 폴더> <답.csv>      시험 몫 점수(줄번호,점수)
  python3 -I code/P111_해법.py 맞혀보기 <방 폴더>          익히는 몫 안에서 앞 해로 익혀 뒤 해를 맞힘
  python3 -I code/P111_해법.py 까닭 <방 폴더> <까닭.csv>  짚인 공고마다 크게 올린 까닭 둘

기술평가비율·가격평가비율은 쓰지 않는다: 2024년까지의 공고에서 이 칸은 결과가 나온 뒤에 채워진 것으로 보인다(새는 칸).
2025년에 나라장터가 바뀌어 뜻이 달라진 칸(품목제한·참가제한·낙찰방법·지역제한기준)도 쓰지 않는다.
"""
import csv, math, sys
import numpy as np, pandas as pd
from scipy.sparse import hstack, csr_matrix
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

씨앗 = 111
갈래 = ['입찰방식', '계약방법', '용역구분', '품목_대', '품목_중', '품목_소', '업종제한', '공동수급방식',
      '공동수급지역제한', 'PQ심사', '실적경쟁', '국제입찰', '정보화사업', '예정가격방식', '재입찰허용']
샌칸 = ['기술평가비율', '가격평가비율']


def 읽기(길):
    d = pd.read_csv(길, dtype=str, keep_default_na=False)
    if '유찰' in d:
        d['유찰'] = d['유찰'].astype(int)
    return 파생(d)


def 파생(d):
    d['해'] = d['공고일시'].str[:4].astype(int)
    d['하한'] = pd.to_numeric(d['낙찰하한율'], errors='coerce').fillna(0)   # 2025년부터 0 대신 빈칸
    d['재입찰허용'] = d['재입찰허용'].where(d['재입찰허용'] == 'Y', 'N')      # 같은 까닭
    d['업종제한'] = d['업종제한'].where(d['업종제한'] == 'Y', 'N')
    d['PQ심사'] = d['PQ심사'].where(d['PQ심사'] == 'Y', 'N')
    d['틀'] = d['입찰방식'] + '|' + d['계약방법'] + '|' + d['예정가격방식'] + '|' + d['재입찰허용'] + '|' + d['하한'].astype(str)
    d['품목틀'] = d['품목_소'] + '|' + d['틀']
    d['기관틀'] = d['수요기관'] + '|' + d['예정가격방식'] + '|' + d['재입찰허용']
    d['공고기관틀'] = d['공고기관'] + '|' + d['예정가격방식'] + '|' + d['재입찰허용']
    # 해마다 되풀이되는 공고: 숫자를 뺀 이름
    d['사업'] = d['수요기관'] + '|' + d['공고이름'].map(lambda s: ''.join(c for c in s if c.isalpha()))
    return d


열쇠 = {'수요기관': 10, '공고기관': 10, '품목_소': 10, '틀': 10, '품목틀': 10, '기관틀': 5, '공고기관틀': 5, '사업': 2}


def 지난값(배움, 볼것):
    """누른 유찰률과 건수(배움의 결과만)."""
    바탕 = 배움['유찰'].mean()
    out = {}
    for k, m in 열쇠.items():
        g = 배움.groupby(k)['유찰'].agg(['sum', 'size'])
        율 = (g['sum'] + m * 바탕) / (g['size'] + m)
        out['지난_' + k] = 볼것[k].map(율).fillna(바탕).to_numpy()
        out['건수_' + k] = np.log1p(볼것[k].map(g['size']).fillna(0).to_numpy())
    return pd.DataFrame(out, index=볼것.index)


def 수(d):
    t = {k: pd.to_datetime(d[k], errors='coerce') for k in ['공고일시', '입찰시작', '입찰마감', '개찰예정']}
    날 = lambda a, b: ((t[b] - t[a]).dt.total_seconds() / 86400).clip(-5, 120)
    돈 = pd.to_numeric(d['추정가격'], errors='coerce').fillna(0)
    예산 = pd.to_numeric(d['배정예산'], errors='coerce').fillna(0)
    x = pd.DataFrame({
        '공고에서마감까지': 날('공고일시', '입찰마감'), '공고에서개찰까지': 날('공고일시', '개찰예정'),
        '공고에서시작까지': 날('공고일시', '입찰시작'), '입찰받는날수': 날('입찰시작', '입찰마감'),
        '마감에서개찰까지': 날('입찰마감', '개찰예정'),
        '금액': np.log1p(돈), '예산': np.log1p(예산), '하한': d['하한'],
        '달': t['공고일시'].dt.month, '요일': t['공고일시'].dt.dayofweek, '시': t['공고일시'].dt.hour,
        '마감시': t['입찰마감'].dt.hour, '이름길이': d['공고이름'].str.len(),
        '긴급': d['공고이름'].str.contains('긴급').astype(int),
        '대신공고': (d['수요기관'] != d['공고기관']).astype(int)}, index=d.index)
    return x


def 배움지난값(배움):
    """배우는 줄의 지난 값은 그 줄보다 앞선 해의 결과로만 만든다(첫 해는 셈에서 뺀다)."""
    칸 = []
    for y in sorted(배움['해'].unique())[1:]:
        칸.append(지난값(배움[배움['해'] < y], 배움[배움['해'] == y]))
    return pd.concat(칸).sort_index()


def 익히기(배움, 샌것=False):
    """배운 것을 담은 '점수 매기는 함수'를 돌려준다."""
    배움 = 배움.reset_index(drop=True)
    지난b = 배움지난값(배움)
    b = 배움.loc[지난b.index]
    y = b['유찰'].to_numpy()
    Xb = pd.concat([수(b), 지난b], axis=1)
    갈 = 갈래 + (샌칸 if 샌것 else [])
    번호 = {c: {v: i for i, v in enumerate(sorted(b[c].value_counts().loc[lambda s: s >= 20].index))} for c in 갈}
    for c in 갈:
        Xb[c] = b[c].map(번호[c]).fillna(-1)
    나무들 = []
    for s in range(3):
        m = HistGradientBoostingClassifier(max_iter=250, learning_rate=0.04, max_leaf_nodes=12, min_samples_leaf=40,
                                           l2_regularization=5, max_features=0.4, random_state=씨앗 + s)
        나무들.append(m.fit(Xb, y))
    # 낱말 회귀: 이름 조각 + 갈래 + 눌러 놓은 수
    tv = TfidfVectorizer(analyzer='char_wb', ngram_range=(2, 4), min_df=5, sublinear_tf=True)
    갈글 = lambda d: d.apply(lambda r: ' '.join(f'{c}={r[c]}'.replace(' ', '_') for c in 갈 + ['수요기관']), axis=1)
    cv = TfidfVectorizer(token_pattern=r'\S+', lowercase=False, min_df=3, use_idf=False, binary=True, norm=None)
    로짓 = lambda p: np.log(p / (1 - p))
    숫 = lambda d, 지: np.column_stack([로짓(지[[c for c in 지 if c.startswith('지난_')]].to_numpy()),
                                    수(d)[['공고에서마감까지', '입찰받는날수', '금액', '하한', '긴급']].fillna(0).to_numpy()])
    sc = StandardScaler()
    A = hstack([tv.fit_transform(b['공고이름']) * 2, cv.fit_transform(갈글(b)) * 0.5, csr_matrix(sc.fit_transform(숫(b, 지난b)) * 0.5)]).tocsr()
    회귀 = LogisticRegression(C=0.3, max_iter=2000).fit(A, y)

    def 점수(볼것, 자세히=False):
        볼것 = 볼것.reset_index(drop=True)
        지난v = 지난값(배움, 볼것)
        Xv = pd.concat([수(볼것), 지난v], axis=1)
        for c in 갈:
            Xv[c] = 볼것[c].map(번호[c]).fillna(-1)
        나무 = sum(m.predict_proba(Xv)[:, 1] for m in 나무들) / len(나무들)
        B = hstack([tv.transform(볼것['공고이름']) * 2, cv.transform(갈글(볼것)) * 0.5,
                    csr_matrix(sc.transform(숫(볼것, 지난v)) * 0.5)]).tocsr()
        회 = 회귀.predict_proba(B)[:, 1]
        끝 = 0.5 * 로짓(나무.clip(1e-4, 1 - 1e-4)) + 0.5 * 로짓(회.clip(1e-4, 1 - 1e-4))   # 반반(고르지 않고 미리 정함)
        return (끝, 나무, 회, 지난v) if 자세히 else 끝
    return 점수


def 맞은몫(점수, 유찰, 몫=0.1):
    n = math.ceil(len(점수) * 몫)
    차례 = np.argsort(-np.asarray(점수), kind='stable')[:n]
    return np.asarray(유찰)[차례].mean()


def 맞혀보기(방):
    a = 읽기(방 + '/익히는몫.csv')
    print('나눔 | 기저 | 수요기관 | 품목x틀 | 나무 | 낱말 | 섞음 || 도서관·독서: 기저·수요기관·섞음 || 샌칸까지 쓰면')
    for 끝해, 볼해 in [(2021, [2022]), (2019, [2020, 2021, 2022]), (2018, [2019, 2020, 2021, 2022])]:
        배, 볼 = a[a['해'] <= 끝해], a[a['해'].isin(볼해)].reset_index(drop=True)
        s, n, h, z = 익히기(배)(볼, 자세히=True)
        샌 = 익히기(배, 샌것=True)(볼)
        u = 볼['유찰']; q = 볼['공고이름'].str.contains('도서관|독서').to_numpy()
        f = lambda *v: ' '.join('%.1f' % (100 * x) for x in v)
        print(f'~{끝해}→{볼해[0]}~{볼해[-1]} {len(볼)}건 |', f(u.mean(), 맞은몫(z['지난_수요기관'], u), 맞은몫(z['지난_품목틀'], u),
              맞은몫(n, u), 맞은몫(h, u), 맞은몫(s, u)), '||', f(u[q].mean(), 맞은몫(z['지난_수요기관'][q], u[q]), 맞은몫(s[q], u[q])),
              '||', f(맞은몫(샌, u)), flush=True)


갈래말 = {'기관': '이 기관(또는 공고를 대신 내는 기관)의 지난 공고가 자주 유찰됐다',
       '방식': '입찰·계약·예정가격 방식이 유찰이 잦은 꼴이다', '품목': '이 품목이 유찰이 잦다',
       '이름': '공고 이름의 낱말이나 같은 이름의 지난 공고가 유찰 쪽이다',
       '기간': '공고·입찰 날짜와 기간이 유찰 쪽이다', '금액': '금액이 유찰 쪽이다'}


def 보통으로(a, d, 무엇):
    """한 묶음의 칸만 '보통 공고'의 값으로 바꾼 표."""
    d, 흔 = d.copy(), lambda c: a[c].mode()[0]
    if 무엇 == '기관':
        d['수요기관'] = d['공고기관'] = '(모름)'
    elif 무엇 == '이름':
        d['공고이름'] = '용역'
    elif 무엇 == '금액':
        for c in ['추정가격', '배정예산']:
            d[c] = str(pd.to_numeric(a[c], errors='coerce').median())
    elif 무엇 == '기간':
        공 = pd.to_datetime(d['공고일시'])
        for c in ['입찰시작', '입찰마감', '개찰예정']:
            차 = (pd.to_datetime(a[c], errors='coerce') - pd.to_datetime(a['공고일시'])).median()
            d[c] = (공 + 차).dt.strftime('%Y-%m-%d %H:%M:%S')
    else:
        묶 = {'품목': ['품목_대', '품목_중', '품목_소'],
             '방식': ['입찰방식', '계약방법', '예정가격방식', '재입찰허용', '낙찰하한율', '공동수급방식', '공동수급지역제한',
                    '업종제한', 'PQ심사', '실적경쟁', '국제입찰', '정보화사업']}[무엇]
        for c in 묶:
            d[c] = 흔(c)
    return 파생(d)


def 까닭(a, d, 점수):
    """짚인 공고마다, 묶음 하나를 보통 값으로 바꿨을 때 점수가 가장 많이 내려가는 둘."""
    본 = 점수(d)
    내림 = pd.DataFrame({k: 본 - 점수(보통으로(a, d, k)) for k in 갈래말})
    return [' / '.join(갈래말[k] for k in r.sort_values(ascending=False).index[:2] if r[k] > 0) for _, r in 내림.iterrows()], 내림


if __name__ == '__main__':
    일, 방 = sys.argv[1], sys.argv[2]
    if 일 == '맞혀보기':
        맞혀보기(방)
    else:
        a, b = 읽기(방 + '/익히는몫.csv'), 읽기(방 + '/시험몫.csv')
        점수 = 익히기(a)
        s = 점수(b)
        if 일 == '답':
            with open(sys.argv[3], 'w', newline='') as f:
                w = csv.writer(f)
                w.writerow(['줄번호', '점수'])
                w.writerows((n, '%.9f' % v) for n, v in zip(b['줄번호'], s))
        elif 일 == '까닭':
            위 = b.iloc[np.argsort(-s, kind='stable')[:math.ceil(len(b) * 0.1)]].reset_index(drop=True)
            말, 내림 = 까닭(a, 위, 점수)
            pd.DataFrame({'줄번호': 위['줄번호'], '까닭': 말}).to_csv(sys.argv[3], index=False)
            print('가장 큰 까닭의 갈래:', 내림.idxmax(axis=1).value_counts().to_dict())
            print('짚인 공고의 해:', 위['해'].value_counts().sort_index().to_dict(), '/ 전체', b['해'].value_counts().sort_index().to_dict())
            print('짚인 것의 예정가격방식:', 위['예정가격방식'].value_counts().to_dict(), '평가비율 빈칸', (위['기술평가비율'] == '').mean().round(3))
            print('처음 보는 기관:', (~위['수요기관'].isin(a['수요기관'])).mean().round(3), '/ 전체', (~b['수요기관'].isin(a['수요기관'])).mean().round(3))
