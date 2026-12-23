"""유찰 예측. python3 풀이.py <익히는몫.csv> <시험몫.csv> <답 경로>
기술·가격평가비율은 쓰지 않는다: 옛 자료에서 빈칸 여부가 개찰 결과 뒤에 정해진다(사후 정보)."""
import sys, re
import numpy as np, pandas as pd, scipy.sparse as sp
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier, ExtraTreesClassifier
from sklearn.model_selection import KFold

CAT = ['입찰방식','계약방법','용역구분','품목_대','품목_중','품목_소','업종제한','공동수급방식',
       '공동수급지역제한','PQ심사','실적경쟁','지명경쟁','국제입찰','예정가격방식','재입찰허용','정보화','기관종류','같은기관']
WORDS = ['긴급','연구','학술','기본계획','타당성','설계','감리','전시','축제','행사','공연','운영','위탁','관리','청소','폐기물',
         '시스템','구축','유지','홍보','영상','콘텐츠','번역','조사','발굴','도서관','박물관','미술관','문화재','교육','버스','여행',
         '보험','디자인','제작','개발','컨설팅','평가','석면','수립','활용','보수','정비','인쇄','DB','데이터','디지털','국제','해외','공모']

def clean_name(s):
    s = re.sub(r'(19|20)\d\d', ' ', s)
    s = re.sub(r'\d+', '0', s)
    return re.sub(r'[^0-9A-Za-z가-힣]+', ' ', s).strip()

def org_type(s):
    for k, p in [('교육','교육청|교육지원청|학교'),('대학','대학'),('재단','재단|진흥원|공사|공단|센터|협회|연구원|법인'),
                 ('광역','^(서울특별시|부산광역시|대구광역시|인천광역시|광주광역시|대전광역시|울산광역시|세종특별자치시|경기도|강원\\S*도|충청\\S도|전\\S+도|경상\\S도|제주\\S+)$'),
                 ('시군구','[시군구]$'),('국가','부$|청$|처$|원$|관$')]:
        if re.search(p, s): return k
    return '기타'

def prep(path):
    d = pd.read_csv(path, dtype=str)
    o = pd.DataFrame(index=d.index)
    o['이름'] = d['공고이름'].fillna('').map(clean_name)
    o['기관'] = d['수요기관'].fillna(''); o['공고기관'] = d['공고기관'].fillna('')
    # 2025년 새 나라장터의 표기 차이를 옛 표기에 맞춘다
    o['정보화'] = d['정보화사업'].notna().map({True:'Y',False:'N'})
    d['업종제한'] = d['업종제한'].fillna('N'); d['PQ심사'] = d['PQ심사'].fillna('N')
    d['재입찰허용'] = d['재입찰허용'].fillna('N')
    d['공동수급방식'] = d['공동수급방식'].fillna('').str.replace('공동이행 또는 분담이행','혼합방식')
    o['기관종류'] = o['기관'].map(org_type); o['같은기관'] = (o['기관']==o['공고기관']).map({True:'Y',False:'N'})
    for c in CAT:
        if c not in o: o[c] = d[c].fillna('없음')
    t = {c: pd.to_datetime(d[c], errors='coerce') for c in ['공고일시','입찰시작','입찰마감','개찰예정']}
    h = lambda a, b: (t[b]-t[a]).dt.total_seconds()/86400
    n = pd.DataFrame(index=d.index)
    n['공고_개찰'] = h('공고일시','개찰예정').clip(-1,120); n['시작_마감'] = h('입찰시작','입찰마감').clip(-1,120)
    n['공고_시작'] = h('공고일시','입찰시작').clip(-1,120); n['마감_개찰'] = h('입찰마감','개찰예정').clip(-1,30)
    n['마감빈칸'] = t['입찰마감'].isna()*1.
    n['월'] = t['공고일시'].dt.month; n['요일'] = t['공고일시'].dt.dayofweek; n['시'] = t['공고일시'].dt.hour
    n['개찰요일'] = t['개찰예정'].dt.dayofweek; n['개찰시'] = t['개찰예정'].dt.hour; n['개찰월'] = t['개찰예정'].dt.month
    pr, bg = (pd.to_numeric(d[c], errors='coerce').clip(lower=1) for c in ['추정가격','배정예산'])
    n['로그가격'] = np.log10(pr); n['로그예산'] = np.log10(bg); n['예산비'] = (bg/pr).clip(0,5)
    n['하한율'] = pd.to_numeric(d['낙찰하한율'], errors='coerce').fillna(0)
    n['백만단위'] = (bg % 1e6 == 0)*1.
    raw = d['공고이름'].fillna('')
    n['이름길이'] = raw.str.len(); n['연도적힘'] = raw.str.contains(r'20\d\d')*1.
    for w in WORDS: n['w_'+w] = raw.str.contains(w)*1.
    return d, o, n, t['공고일시']

def encode(o, y, tr, te, keys, m=8):
    """기관 등 과거 유찰률(축소). 기준은 분류 기대값에서 벗어난 정도."""
    out = np.zeros((len(te), 2*len(keys)))
    for j, k in enumerate(keys):
        g = pd.DataFrame({'k': k.iloc[tr].values, 'y': y[tr]}).groupby('k').y.agg(['sum','size'])
        p = y[tr].mean(); kk = k.iloc[te]
        s, c = kk.map(g['sum']).fillna(0).values, kk.map(g['size']).fillna(0).values
        out[:,2*j] = (s+m*p)/(c+m); out[:,2*j+1] = np.log1p(c)
    return out

def rank(x): return pd.Series(x).rank().values/len(x)
def logit(p): p = np.clip(p,1e-4,1-1e-4); return np.log(p/(1-p))

def fit_predict(o, n, date, y, tr, te, seeds=3, parts=False):
    """o,n: 익힘+시험을 이어 붙인 표. y 는 tr 자리만 쓴다."""
    age = (date.iloc[tr].max()-date.iloc[tr]).dt.days.values/365.25
    w = 0.5**(age/5)
    big = o['품목_대']+'|'+o['예정가격방식']
    keys = [o['기관'], o['공고기관'], o['기관']+'|'+o['예정가격방식'], o['기관']+'|'+o['품목_중'],
            o['품목_소']+'|'+o['예정가격방식'], big+'|'+o['계약방법']+'|'+o['재입찰허용']]
    # 글자·범주 로지스틱
    f1 = TfidfVectorizer(analyzer='char_wb', ngram_range=(2,4), min_df=4, sublinear_tf=True)
    f2 = TfidfVectorizer(analyzer='word', token_pattern=r'\S+', ngram_range=(1,2), min_df=3, sublinear_tf=True)
    ohe = OneHotEncoder(handle_unknown='ignore', min_frequency=5)
    C = o[CAT+['기관','공고기관']].copy(); C['예x계약'] = o['예정가격방식']+o['계약방법']; C['예x품목'] = o['예정가격방식']+o['품목_소']
    N = n.fillna(n.iloc[tr].median())
    B = pd.DataFrame({'가격': pd.cut(n['로그가격'],[0,7,7.3,7.5,7.7,8,8.3,8.7,9,12]).astype(str),
                      '기간': pd.cut(n['공고_개찰'],[-2,3,5,7,8,10,12,15,20,30,45,200]).astype(str)})
    C = pd.concat([C,B],axis=1); C['예x가격'] = o['예정가격방식']+B['가격']; C['예x기간'] = o['예정가격방식']+B['기간']
    nm = o['이름']; sc = StandardScaler().fit(N.iloc[tr])
    def mat(ix, fit=False):
        a = [f1,f2,ohe]; src = [nm.iloc[ix], nm.iloc[ix], C.iloc[ix]]
        ms = [(q.fit_transform(s) if fit else q.transform(s)) for q,s in zip(a,src)]
        ms[2] = ms[2]*0.7
        return sp.hstack(ms+[sp.csr_matrix(sc.transform(N.iloc[ix]).clip(-4,4)*0.3)]).tocsr()
    Xtr, Xte = mat(tr,True), mat(te)
    lr = lambda: LogisticRegression(C=0.7, max_iter=1000)
    oof = np.zeros(len(tr)); enc = np.zeros((len(tr),2*len(keys)))
    for a,b in KFold(5,shuffle=True,random_state=0).split(tr):
        oof[b] = lr().fit(Xtr[a],y[tr][a],sample_weight=w[a]).predict_proba(Xtr[b])[:,1]
        enc[b] = encode(o,y,tr[a],tr[b],keys)
    plr = lr().fit(Xtr,y[tr],sample_weight=w).predict_proba(Xte)[:,1]
    ete = encode(o,y,tr,te,keys)
    # 범주 번호
    cod = np.zeros((len(o),len(CAT)))
    for j,c in enumerate(CAT):
        v = o[c].iloc[tr].value_counts(); v = v[v>=10].index[:200]
        cod[:,j] = o[c].map({k:i for i,k in enumerate(v)}).fillna(len(v)).values
    nv = N.values
    Gtr = np.hstack([cod[tr],nv[tr],enc,logit(oof)[:,None]]); Gte = np.hstack([cod[te],nv[te],ete,logit(plr)[:,None]])
    ph = np.zeros(len(te)); pe = np.zeros(len(te))
    for s in range(seeds):
        ph += HistGradientBoostingClassifier(learning_rate=0.035,max_iter=260,max_leaf_nodes=15,min_samples_leaf=40,
              l2_regularization=5,max_features=0.3,categorical_features=list(range(len(CAT))),random_state=s
              ).fit(Gtr,y[tr],sample_weight=w).predict_proba(Gte)[:,1]/seeds
        pe += ExtraTreesClassifier(400,min_samples_leaf=4,max_features=0.3,n_jobs=-1,random_state=s
              ).fit(Gtr,y[tr],sample_weight=w).predict_proba(Gte)[:,1]/seeds
    mix = (logit(plr)*0.25+logit(ph)*0.4+logit(pe)*0.35)
    return dict(lr=plr,hgb=ph,et=pe,mix=mix) if parts else mix

def main(a, b, out):
    d1,o1,n1,t1 = prep(a); d2,o2,n2,t2 = prep(b)
    o,n,t = (pd.concat(x,ignore_index=True) for x in [(o1,o2),(n1,n2),(t1,t2)])
    y = np.r_[d1['유찰'].astype(int).values, np.zeros(len(d2),int)]
    s = fit_predict(o,n,t,y,np.arange(len(d1)),np.arange(len(d1),len(o)))
    p = 1/(1+np.exp(-s))
    pd.DataFrame({'줄번호':d2['줄번호'],'점수':np.round(p,8)}).to_csv(out,index=False)

if __name__ == '__main__': main(*sys.argv[1:4])
