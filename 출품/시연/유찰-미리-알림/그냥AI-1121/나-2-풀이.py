"""유찰 짚기. python3 풀이.py <익히는몫.csv> <시험몫.csv> <답.csv>
기술·가격평가비율은 쓰지 않는다: 2024년까지 이 칸은 개찰이 끝난 공고에만 채워지는 모습이라 답이 샌다."""
import sys, re
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, ExtraTreesClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, normalize
from scipy.sparse import hstack, csr_matrix

CAT = ['입찰방식','계약방법','용역구분','품목_대','품목_중','품목_소','공동수급방식','예정가격방식','정보화사업','업종제한','국제입찰','지명경쟁','실적경쟁','공동수급지역제한']
WORDS = ['긴급','연구','조사','운영','위탁','행사','축제','전시','설계','감리','청소','폐기','시스템','구축','유지','홍보','콘텐츠','영상','제작','교육','캠프','여행','버스','보험','급식','번역','해외','국제','발굴','학술','기본계획','타당성','컨설팅','평가','공연','도서관','박물관']

def clean_name(s):
    s = re.sub(r'\d+', ' ', s)
    return re.sub(r'[^가-힣A-Za-z]+', ' ', s).strip()

def base(d):
    d = d.reset_index(drop=True)
    X = pd.DataFrame(index=d.index)
    t = {c: pd.to_datetime(d[c], errors='coerce') for c in ['공고일시','입찰시작','입찰마감','개찰예정']}
    day = lambda a, b: (t[a]-t[b]).dt.total_seconds()/86400
    X['공고_개찰'] = day('개찰예정','공고일시').clip(-1, 120)
    X['공고_시작'] = day('입찰시작','공고일시').clip(-1, 90)
    X['시작_마감'] = day('입찰마감','입찰시작').clip(-1, 90)
    X['마감_개찰'] = day('개찰예정','입찰마감').clip(-1, 30)
    X['개찰시'] = t['개찰예정'].dt.hour; X['공고시'] = t['공고일시'].dt.hour
    X['월'] = t['공고일시'].dt.month; X['개찰요일'] = t['개찰예정'].dt.dayofweek
    p = pd.to_numeric(d['추정가격'], errors='coerce'); b = pd.to_numeric(d['배정예산'], errors='coerce')
    X['가격'] = np.log1p(p.fillna(b).clip(lower=0)); X['예산비'] = (b/p.where(p > 0)).clip(0, 3)
    r = pd.to_numeric(d['낙찰하한율'], errors='coerce').fillna(0); X['하한율'] = r
    X['이름길이'] = d['공고이름'].str.len()
    X['위탁공고'] = (d['수요기관'] != d['공고기관']).astype(int)
    for w in WORDS: X['w_'+w] = d['공고이름'].str.contains(w).astype(int)
    C = d[CAT].copy()
    C['업종제한'] = C['업종제한'].fillna('N')
    return X, C.fillna('없음').astype(str)

def org_key(s): return s.str.replace(r'\s+|재단법인|\(재\)|㈜|주식회사', '', regex=True)

def history(q, h, same):
    """q 공고마다 h(정답 있는 공고) 가운데 그보다 먼저 개찰된 것으로 낸 유찰률. same=True 면 q 가 h 자신."""
    out = np.full((len(q), 9), np.nan)
    if same: groups = [(g.index.values, h[h['_열림'] < s]) for s, g in q.groupby(q['_달'])]
    else: groups = [(q.index.values, h)]
    for idx, past in groups:
        if len(past) < 200: continue
        m = past['유찰'].mean(); cur = q.loc[idx]
        res = past['유찰'] - past['_군'].map(past.groupby('_군')['유찰'].mean())
        for j, c in enumerate(['_수', '_공', '품목_소']):
            g = past.groupby(c)['유찰'].agg(['sum', 'size']); rs = res.groupby(past[c]).sum()
            n = cur[c].map(g['size']).fillna(0)
            if c != '품목_소':
                out[idx, 2*j] = cur[c].map(rs).fillna(0)/(n+8); out[idx, 2*j+1] = np.log1p(n)
            else: out[idx, 4] = (cur[c].map(g['sum']).fillna(0)+8*m)/(n+8)
        v = TfidfVectorizer(analyzer='char_wb', ngram_range=(2, 3), min_df=2, sublinear_tf=True)
        P = v.fit_transform(past['_이름']); Q = v.transform(cur['_이름'])
        yy = past['유찰'].values; po = past['_수'].to_numpy(dtype=object); co = cur['_수'].to_numpy(dtype=object)
        for s in range(0, len(idx), 1000):
            S = (Q[s:s+1000] @ P.T).toarray()
            So = S + 0.3*(co[s:s+1000, None] == po[None, :])
            for k, M in ((0, S), (1, So)):
                top = np.argpartition(-M, 15, axis=1)[:, :15]; w = np.take_along_axis(M, top, 1)**3
                out[idx[s:s+1000], 5+2*k] = ((w*yy[top]).sum(1)+.3*m)/(w.sum(1)+.3)
                out[idx[s:s+1000], 6+2*k] = np.take_along_axis(M, top, 1).max(1)
    return pd.DataFrame(out, columns=['수요률','수요수','공고률','공고수','품목률','닮은률','닮음','닮은률2','닮음2'])

def prep(d):
    d = d.reset_index(drop=True).copy(); t = pd.to_datetime(d['공고일시'])
    d['_달'] = t.dt.to_period('Q').dt.start_time; d['_열림'] = pd.to_datetime(d['개찰예정'], errors='coerce').fillna(t)
    d['_수'] = org_key(d['수요기관']); d['_공'] = org_key(d['공고기관']); d['_이름'] = d['공고이름'].map(clean_name)
    d['_군'] = d['예정가격방식'].astype(str)+d['용역구분'].astype(str)
    return d

def rank(v): return pd.Series(v).rank(pct=True).values

def models(tr, te):
    tr, te = prep(tr), prep(te); y = tr['유찰'].astype(int).values
    A, CA = base(tr); B, CB = base(te)
    HA, HB = history(tr, tr, True), history(te, tr, False)
    age = (pd.to_datetime(tr['공고일시']).max()-pd.to_datetime(tr['공고일시'])).dt.days/365.25
    w = np.exp(-age.values/5)
    E = OneHotEncoder(handle_unknown='ignore', min_frequency=15).fit(CA)
    def dense(X, C, H): return np.hstack([X.values.astype(float), H.values, E.transform(C).toarray()])
    DA, DB = dense(A, CA, HA), dense(B, CB, HB); P = {}
    g = np.zeros(len(te))
    for s in range(6):
        g += HistGradientBoostingClassifier(max_iter=260, learning_rate=.035, max_leaf_nodes=15, min_samples_leaf=30, l2_regularization=5, max_features=.3, random_state=s).fit(DA, y, sample_weight=w).predict_proba(DB)[:, 1]/6
    P['gb'] = g
    P['et'] = ExtraTreesClassifier(600, min_samples_leaf=3, max_features=.3, n_jobs=-1, random_state=0).fit(np.nan_to_num(DA, nan=-1), y, sample_weight=w).predict_proba(np.nan_to_num(DB, nan=-1))[:, 1]
    v = TfidfVectorizer(analyzer='char_wb', ngram_range=(2, 4), min_df=4, sublinear_tf=True); vo = TfidfVectorizer(analyzer='char_wb', ngram_range=(2, 3), min_df=4)
    num = ['공고_개찰','공고_시작','시작_마감','마감_개찰','가격','개찰시','하한율','월']
    from sklearn.preprocessing import KBinsDiscretizer
    K = KBinsDiscretizer(8, encode='onehot', strategy='quantile').fit(A[num].fillna(-1))
    f = lambda d, X, C, first: hstack([(v.fit_transform if first else v.transform)(d['_이름']), .7*(vo.fit_transform if first else vo.transform)(d['_수']), .5*E.transform(C), .5*K.transform(X[num].fillna(-1))]).tocsr()
    LA = f(tr, A, CA, True); LB = f(te, B, CB, False)
    P['lr'] = LogisticRegression(C=1.0, max_iter=2000).fit(LA, y, sample_weight=w).predict_proba(LB)[:, 1]
    return P

def blend(P):
    lo = lambda p: np.log(np.clip(p, 1e-4, 1-1e-4)/(1-np.clip(p, 1e-4, 1-1e-4)))
    return 1/(1+np.exp(-(lo(P['gb'])+lo(P['et'])+lo(P['lr']))/3))

if __name__ == '__main__':
    tr = pd.read_csv(sys.argv[1], encoding='utf-8-sig'); te = pd.read_csv(sys.argv[2], encoding='utf-8-sig')
    s = blend(models(tr, te))
    pd.DataFrame({'줄번호': te['줄번호'], '점수': np.round(s, 6)}).to_csv(sys.argv[3], index=False, encoding='utf-8')
