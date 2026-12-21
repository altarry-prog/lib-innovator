"""P035 공사 사업 → 건축물대장 도서관 자동 맞춤 시험.
쓰는 법: GOVLIB=<gov-lib-data> python3 code/P035_잇기시험.py <P035_사업_엄격.csv> <출력 표본.csv>
규칙: 사업의 계약기관·수요기관 이름에 건축물대장 줄의 시군구 이름(예 '부천시', '강릉시')이 들고,
도서관 핵심 이름(이름에서 앞의 시군구명(끝 시·군·구 있거나 없거나)과 바로 뒤 '시립|구립|군립', 또는 맨 앞 '시립|구립|군립|도립|공립'을 뗀 것, 예 '북부도서관')이 공사명에 들면 맞춤.
후보가 둘 이상이면 가장 긴 핵심 이름. 표본: 규모 5억 이상 사업 중 난수 씨앗 35 로 30건.
"""
import os, sys, re
import pandas as pd
G = os.environ.get('GOVLIB', '../gov-lib-data')
b = pd.read_csv(os.path.join(G, 'data/building/library_building.csv'), encoding='utf-8-sig', dtype=str)
def core(r):
    n = r['이름']; sg = r['시군구']
    base = re.sub(r'(시|군|구)$', '', sg)
    n = re.sub('^(' + re.escape(sg) + '|' + re.escape(base) + ')(시립|구립|군립)?', '', n)
    n = re.sub(r'^(특별자치)?(시립|구립|군립|도립|공립|립)', '', n)
    return n.strip()
b['핵심'] = b.apply(core, axis=1)
p = pd.read_csv(sys.argv[1], encoding='utf-8-sig')
def match(r):
    org = f"{r['계약기관']} {r['수요기관']}"
    cand = b[b['시군구'].apply(lambda s: isinstance(s, str) and s in org)]
    cand = cand[cand['핵심'].apply(lambda k: len(k) >= 3 and k in str(r['공사명']))]
    if len(cand) == 0: return pd.Series({'맞춘도서관': '', '맞춘시군구': ''})
    c = cand.loc[cand['핵심'].str.len().idxmax()]
    return pd.Series({'맞춘도서관': c['이름'], '맞춘시군구': c['시군구']})
p = pd.concat([p, p.apply(match, axis=1)], axis=1)
big = p[p['규모'] >= 5e8]
print('사업', len(p), '맞춤', (p['맞춘도서관'] != '').sum(), '| 5억+', len(big), '맞춤', (big['맞춘도서관'] != '').sum())
smp = big.sample(30, random_state=35)[['연도', '규모', '공사명', '계약기관', '맞춘도서관']]
smp.to_csv(sys.argv[2], index=False, encoding='utf-8-sig')
pd.set_option('display.width', 250); print(smp.to_string())

# 맛보기: 30년 이상(사용승인 <= 1996) 건물 중 2016~ 5억+ 고쳐 짓기 사업이 이어진 곳
b['y'] = pd.to_numeric(b['사용승인연도'], errors='coerce')
old = b[b.y <= 1996]
hit = set(big['맞춘도서관']) - {''}
print('30년+ 건물', len(old), '중 5억+ 사업 이어짐', old['이름'].isin(hit).sum())
print('부천 30년+:', old[old['시군구'].str.contains('부천', na=False)][['이름']].assign(이어짐=lambda d: d['이름'].isin(hit)).to_string())
