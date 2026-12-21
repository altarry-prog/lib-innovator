"""P038 심화 설계(2026-12-22 03:25, 팀장 Fable 5.2) — 연구원 코드(P038_고정효과.py)를 불러 쓰지 않고 따로 짬.
쓰는 법: python3 -I code/P038_심화_설계.py <gov-lib-data>
핵심: 대출 칸이 '전 학년도 실적'이라면(정렬 B) 공시 t 의 대출 = 학년도 t-1, 인력 = t 년 현원.
 → 처치 전 추세 시험과 '미래 처치' 시험을 할 수 있다(정의는 lab/board/P038/2026-12-22-0325-팀장-심화.md).
"""
import sys, numpy as np, pandas as pd, statsmodels.formula.api as smf
G = sys.argv[1] + '/data/schoollib'
rows = []
for yr in (2024, 2025, 2026):
    for lv in ('초등', '중학교', '고등학교'):
        o = pd.read_csv(f'{G}/{yr}/{lv}_운영현황.csv', dtype=str, encoding='utf-8-sig')
        u = pd.read_csv(f'{G}/{yr}/{lv}_이용현황.csv', dtype=str, encoding='utf-8-sig')
        for d in (o, u):
            dup = d.SCHUL_CODE.duplicated(keep=False)
            d.drop(d[dup & (d['시군구코드_조회'] == '41590')].index, inplace=True)
            assert not d.SCHUL_CODE.duplicated().any()
        m = o[['SCHUL_CODE', 'LBRRY_CRQFC_RET_STAFF_FGR', 'LBRRY_CRQFC_UN_RET_STAFF_FGR', 'ATPT_OFCDC_ORG_NM', 'FOND_SC_CODE', 'ADRCD_CD']].merge(
            u[['SCHUL_CODE', 'LBRRY_LN_DTA_FGR', 'LYR_ALL_STDNT_FGR']], on='SCHUL_CODE')
        m['yr'] = yr; m['lv'] = lv; rows.append(m)
d = pd.concat(rows)
for c in ('LBRRY_CRQFC_RET_STAFF_FGR', 'LBRRY_CRQFC_UN_RET_STAFF_FGR'): d[c] = pd.to_numeric(d[c], errors='coerce').fillna(0)
d['ln'] = pd.to_numeric(d.LBRRY_LN_DTA_FGR, errors='coerce'); d['st'] = pd.to_numeric(d.LYR_ALL_STDNT_FGR, errors='coerce')
d = d.dropna(subset=['ln', 'st'])
d['D'] = (d.LBRRY_CRQFC_RET_STAFF_FGR >= 1).astype(int)
d['W'] = ((d.LBRRY_CRQFC_RET_STAFF_FGR + d.LBRRY_CRQFC_UN_RET_STAFF_FGR) >= 1).astype(int)
w = d.pivot_table(index=['SCHUL_CODE', 'lv'], columns='yr', values=['ln', 'st', 'D', 'W'], aggfunc='first').dropna()
w.columns = [f'{a}{b}' for a, b in w.columns]; w = w.reset_index()
last = d[d.yr == 2026].drop_duplicates(['SCHUL_CODE', 'lv'])[['SCHUL_CODE', 'lv', 'ATPT_OFCDC_ORG_NM', 'FOND_SC_CODE', 'ADRCD_CD']]
w = w.merge(last, on=['SCHUL_CODE', 'lv'])
n0 = len(w)
w = w[~w.ATPT_OFCDC_ORG_NM.str.contains('광주|전남|세종')]; n1 = len(w)
ok = (w[['st2024', 'st2025', 'st2026']].min(axis=1) >= 30) & (w[['ln2024', 'ln2025', 'ln2026']].min(axis=1) > 0) & \
     (w.st2026 / w.st2024 >= 0.7) & (w.st2026 / w.st2024 <= 1 / 0.7)
w = w[ok].copy(); print('표본', n0, '→', n1, '→', len(w))
for y in (2024, 2025, 2026): w[f'y{y}'] = w[f'ln{y}'] / w[f'st{y}']; w[f'l{y}'] = np.log(w[f'y{y}'])
w['post'] = w.l2026 - w.l2025; w['pre'] = w.l2025 - w.l2024
w['postR'] = w.y2026 - w.y2025; w['preR'] = w.y2025 - w.y2024
w['sido'] = w.ATPT_OFCDC_ORG_NM
def est(sub, tcol, ycol, label, fe='C(lv):C(sido)'):
    r = smf.ols(f'{ycol} ~ {tcol} + {fe}', data=sub).fit(cov_type='HC1')
    b, se = r.params[tcol], r.bse[tcol]
    print(f'  {label:<34} n처치 {int(sub[tcol].sum()):>4} n비교 {int((1-sub[tcol]).sum()):>5}  b {b:+.4f}  se {se:.4f}  95% [{b-1.96*se:+.4f}, {b+1.96*se:+.4f}]')
    return b, se
def block(name, w, dcol):
    print('==', name)
    a = w[(w[f'{dcol}2024'] == 0)].copy()
    a['T'] = (a[f'{dcol}2025'] == 1).astype(int)                       # 2025 에 생김(2026 값 상관없음)
    print(' [생김] 처치=(0,1,·) 비교=(0,0,·)')
    for lab, s in [('모두', a)] + [(lv, a[a.lv == lv]) for lv in ('초등', '중학교', '고등학교')]:
        fe = 'C(lv):C(sido)' if lab == '모두' else 'C(sido)'
        est(s, 'T', 'post', f'{lab} 본효과 ln(26)-ln(25)', fe); est(s, 'T', 'pre', f'{lab} 전추세 ln(25)-ln(24)', fe)
    est(a, 'T', 'postR', '모두 본효과(권)'); est(a, 'T', 'preR', '모두 전추세(권)')
    f = a[a[f'{dcol}2025'] == 0].copy(); f['T'] = (f[f'{dcol}2026'] == 1).astype(int)
    print(' [미래 처치] (0,0,1) 대 (0,0,0) — 정렬 B 가 맞고 고른 치우침이 없으면 0')
    est(f, 'T', 'post', '모두 ln(26)-ln(25)'); est(f, 'T', 'pre', '모두 ln(25)-ln(24)')
    b_ = w[(w[f'{dcol}2024'] == 1)].copy(); b_['T'] = (b_[f'{dcol}2025'] == 0).astype(int)
    print(' [없어짐] 처치=(1,0,·) 비교=(1,1,·)')
    for lab, s in [('모두', b_)] + [(lv, b_[b_.lv == lv]) for lv in ('초등', '중학교', '고등학교')]:
        fe = 'C(lv):C(sido)' if lab == '모두' else 'C(sido)'
        est(s, 'T', 'post', f'{lab} 본효과', fe); est(s, 'T', 'pre', f'{lab} 전추세', fe)
    g = b_[b_[f'{dcol}2025'] == 1].copy(); g['T'] = (g[f'{dcol}2026'] == 0).astype(int)
    print(' [미래 없어짐] (1,1,0) 대 (1,1,1)')
    est(g, 'T', 'post', '모두 ln(26)-ln(25)'); est(g, 'T', 'pre', '모두 ln(25)-ln(24)')
block('엄격판 RET>=1', w, 'D'); block('넓은판 RET+UN>=1', w, 'W')
print('ln 변화의 표준편차(계속 없음, 학교급별):', w[(w.D2024 == 0) & (w.D2025 == 0)].groupby('lv').post.std().round(3).to_dict())
