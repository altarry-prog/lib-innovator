"""쓰는 법: python3 풀이.py <익히는몫.csv> <시험몫.csv> <답.csv>
공고 전에 정하는 칸만으로 유찰 점수를 매긴다.
기술평가비율·가격평가비율은 쓰지 않는다: 2016~2022년에는 비예가 공고에서 이 칸이 비면 유찰 74%,
차 있으면 11% 로, 개찰이 끝난 뒤 채워진 흔적이 뚜렷하다(결과가 새는 칸)."""
import math
import re
import sys
import numpy as np
import pandas as pd
import scipy.sparse as sp
from sklearn.decomposition import TruncatedSVD
from sklearn.ensemble import ExtraTreesClassifier, HistGradientBoostingClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import OneHotEncoder

범주 = ['입찰방식', '계약방법', '용역구분', '품목_대', '품목_중', '품목_소', '공동수급방식',
      '예정가격방식', '재입찰허용', '하한율묶음', '기관종류']
깃발 = ['참가제한', '공동수급지역제한', 'PQ심사', '실적경쟁', '지명경쟁', '국제입찰', '정보화사업']
낱말 = ['연구', '긴급', '협상', '타당성', '기본계획', '홈페이지', '시스템', '구축', '유지', '전시', '축제',
      '행사', '운영', '위탁', '대행', '조사', '감리', '설계', '폐기물', '청소', '버스', '여행', '홍보',
      '영상', '콘텐츠', '교육', '컨설팅', '소액', '견적', '수의', '2단계', '제안', '재공고', '프로그램']


def 읽기(p):
    return pd.read_csv(p, dtype=str, keep_default_na=False, encoding='utf-8-sig')


def 이름다듬기(s):
    s = re.sub(r'(19|20)\d\d\s*(학?년도?)?', ' ', s)
    return re.sub(r'\s+', ' ', re.sub(r'\d+', '0', s)).strip()


def 기관종류(s):
    for k, pat in [('조달청', '조달청'), ('교육', '교육청|교육지원청|학교|대학'),
                   ('재단공사', '재단|공사|공단|진흥원|법인|협회|연구원|센터'),
                   ('지자체', '(특별시|광역시|자치시|자치도|도|시|군|구)( |$)')]:
        if re.search(pat, s):
            return k
    return '기타'


def 다듬기(d):
    x = pd.DataFrame(index=d.index)
    for c in ['입찰방식', '계약방법', '용역구분', '품목_대', '품목_중', '품목_소', '예정가격방식', '재입찰허용']:
        x[c] = d[c]
    x['재입찰허용'] = x['재입찰허용'].replace('', 'N')       # 2025년부터 빈칸 = 해당 없음
    x['공동수급방식'] = d['공동수급방식'].str.replace('공동이행 또는 분담이행', '혼합방식')
    r = pd.to_numeric(d['낙찰하한율'], errors='coerce').fillna(0)
    x['하한율묶음'] = r.round(1).astype(str)
    x['기관종류'] = d['수요기관'].map(기관종류)
    x['수요기관'], x['공고기관'] = d['수요기관'], d['공고기관']
    x['이름'] = d['공고이름'].map(이름다듬기)
    n = pd.DataFrame(index=d.index)
    for c in 깃발:
        n[c] = d[c].eq('Y').astype(float)
    n['하한율'] = r
    t = {c: pd.to_datetime(d[c], errors='coerce') for c in ['공고일시', '입찰시작', '입찰마감', '개찰예정']}
    일 = lambda a, b: ((t[b] - t[a]).dt.total_seconds() / 86400).clip(-1, 120)
    n['공고_마감'], n['시작_마감'] = 일('공고일시', '입찰마감'), 일('입찰시작', '입찰마감')
    n['공고_시작'], n['마감_개찰'] = 일('공고일시', '입찰시작'), 일('입찰마감', '개찰예정')
    n['달'], n['요일'] = t['공고일시'].dt.month, t['공고일시'].dt.dayofweek
    n['마감시각'], n['마감요일'] = t['입찰마감'].dt.hour, t['입찰마감'].dt.dayofweek
    v = pd.to_numeric(d['추정가격'], errors='coerce').fillna(0)
    b = pd.to_numeric(d['배정예산'], errors='coerce').fillna(0)
    v = v.where(v > 0, b / 1.1)
    n['금액'] = np.log10(v.clip(lower=1e5))
    n['예산비'] = (b / v.clip(lower=1)).clip(0, 3)
    n['다른기관공고'] = (d['수요기관'] != d['공고기관']).astype(float)
    n['조달청공고'] = d['공고기관'].str.contains('조달청').astype(float)
    n['이름길이'] = d['공고이름'].str.len()
    for w in 낱말:
        n['말_' + w] = d['공고이름'].str.contains(w, regex=False).astype(float)
    return x, n.fillna(-1)


def 기관율(열쇠, y, 새열쇠=None, 기대=None, 새기대=None, k=8, 겹=5):
    """기관별 (실제 유찰 - 종류로 본 기대) 의 줄인 평균. 익히는 몫은 겹 밖 값."""
    def 표(i):
        g = pd.DataFrame({'k': 열쇠[i], 'r': (y - 기대)[i]}).groupby('k').r.agg(['sum', 'size'])
        return g['sum'] / (g['size'] + k)
    f = np.random.RandomState(0).randint(0, 겹, len(y))
    안 = np.zeros(len(y))
    for j in range(겹):
        안[f == j] = pd.Series(열쇠[f == j]).map(표(f != j)).fillna(0)
    return 안, pd.Series(새열쇠).map(표(np.ones(len(y), bool))).fillna(0).values


def 순위(p):
    return pd.Series(p).rank(pct=True).values


def 점수들(a, b, y, 씨=3):
    xa, na = 다듬기(a)
    xb, nb = 다듬기(b)
    y = np.asarray(y, float)
    # 기관 칸: 예정가격방식×계약방법 평균을 뺀 나머지
    칸a, 칸b = (z['예정가격방식'] + z['계약방법'] + z['재입찰허용'] for z in (xa, xb))
    g = pd.Series(y).groupby(칸a.values).agg(['sum', 'size'])
    m = (g['sum'] + 10 * y.mean()) / (g['size'] + 10)
    ea, eb = 칸a.map(m).values, 칸b.map(m).fillna(y.mean()).values
    for c in ['수요기관', '공고기관']:
        na['율_' + c], nb['율_' + c] = 기관율(xa[c].values, y, xb[c].values, ea, eb)
    # 글자
    tv = [TfidfVectorizer(analyzer='char_wb', ngram_range=(2, 4), min_df=4, sublinear_tf=True, max_features=60000),
          TfidfVectorizer(analyzer='word', token_pattern=r'[^\s\[\]()·,]+', min_df=3, sublinear_tf=True)]
    Ta = sp.hstack([v.fit_transform(xa['이름']) for v in tv]).tocsr()
    Tb = sp.hstack([v.transform(xb['이름']) for v in tv]).tocsr()
    oh = OneHotEncoder(handle_unknown='ignore', min_frequency=8)
    Oa = oh.fit_transform(xa[범주 + ['수요기관', '공고기관']])
    Ob = oh.transform(xb[범주 + ['수요기관', '공고기관']])
    mu, sd = na.mean(), na.std() + 1e-9
    sa, sb = [((z - mu) / sd).clip(-4, 4).values * .5 for z in (na, nb)]
    칸 = OneHotEncoder(handle_unknown='ignore', min_frequency=15)
    짝 = lambda x: pd.DataFrame({'1': x['예정가격방식'] + x['품목_소'], '2': x['예정가격방식'] + x['계약방법'] + x['재입찰허용'],
                                '3': x['예정가격방식'] + x['입찰방식'], '4': x['예정가격방식'] + x['기관종류']})
    Pa, Pb = 칸.fit_transform(짝(xa)), 칸.transform(짝(xb))
    La, Lb = sp.hstack([Ta, Oa, Pa, sa]).tocsr(), sp.hstack([Tb, Ob, Pb, sb]).tocsr()
    out = {'선형': LogisticRegression(C=.5, max_iter=2000).fit(La, y).predict_proba(Lb)[:, 1]}
    # 나무
    sv = TruncatedSVD(40, random_state=0)
    Sa = sv.fit_transform(Ta)
    Sb = sv.transform(Tb)
    oc = OneHotEncoder(handle_unknown='ignore', min_frequency=30, sparse_output=False)
    Ca, Cb = oc.fit_transform(xa[범주]), oc.transform(xb[범주])
    Ga, Gb = np.hstack([na.values, Ca, Sa]), np.hstack([nb.values, Cb, Sb])
    h, e = 0, 0
    for s in range(씨):
        h = h + HistGradientBoostingClassifier(learning_rate=.04, max_iter=250, max_leaf_nodes=15, min_samples_leaf=40,
                                               l2_regularization=5, max_features=.3, random_state=s).fit(Ga, y).predict_proba(Gb)[:, 1]
        e = e + ExtraTreesClassifier(300, min_samples_leaf=3, max_features=.3, n_jobs=-1, random_state=s).fit(Ga, y).predict_proba(Gb)[:, 1]
    out['부스팅'], out['숲'] = h / 씨, e / 씨
    out['섞음'] = (순위(out['선형']) + 순위(out['부스팅']) + 순위(out['숲'])) / 3
    로짓 = lambda p: np.log(np.clip(p, 1e-4, 1 - 1e-4) / (1 - np.clip(p, 1e-4, 1 - 1e-4)))
    out['섞음로짓'] = (로짓(out['선형']) + 로짓(out['부스팅']) + 로짓(out['숲'])) / 3
    return out


def 상위율(y, p):
    k = math.ceil(len(p) * .1)
    return np.asarray(y)[np.argsort(-np.asarray(p), kind='stable')[:k]].mean()


if __name__ == '__main__':
    a, b = 읽기(sys.argv[1]), 읽기(sys.argv[2])
    p = 점수들(a, b, a['유찰'].astype(int).values)['섞음로짓']
    p = 1 / (1 + np.exp(-p))
    pd.DataFrame({'줄번호': b['줄번호'], '점수': np.round(p, 8)}).to_csv(sys.argv[3], index=False)
