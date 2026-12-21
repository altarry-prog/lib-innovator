"""P035 둘째 바퀴 — 싼 잇기 개선 시험: 공사 → 표준데이터 공공도서관(이름 정규화) → 건축물대장
쓰는 법: GOVLIB=<gov-lib-data> CSTD=<culture-standard> python3 code/P035_잇기2.py <P035_큰공사_시군구.csv> <표본 출력.csv>
(<P035_큰공사_시군구.csv> 는 code/P035_시군구.py 가 만든 것: 엄격판 공공 고쳐 짓기 5억+ 사업과 뽑은 시군구)
규칙
1. 사업의 시군구(P035_시군구.py 규칙 C)가 정해진 것만 잇는다.
2. 그 (시도, 시군구) 안의 표준데이터 공공도서관마다 열쇠 둘: 이름(빈칸 뺀 것), 핵심 이름(P035_시군구.core_name).
   열쇠(4글자 이상, 흔한 이름 GENERIC 제외 — '제주도서관'의 핵심 '도서관' 같은 것이 걸리지 않게)가 공사명(빈칸·괄호 뺀 것)에 들면 맞춤. 여럿이면 가장 긴 열쇠.
   첫 바퀴(code/P035_잇기시험.py)와 다른 점: 맞출 상대가 건축물대장 737관이 아니라 표준데이터 공공도서관 전부.
3. 건물 나이: 맞춘 도서관을 building 의 같은 (시도, 시군구) 줄과 이름 또는 핵심 이름으로 잇는다(같은 규칙).
표본: 5억+ 사업 중 난수 씨앗 22 로 30건(눈 확인용).
"""
import os, sys, re
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib
m = importlib.import_module('P035_시군구')

G = os.environ.get('GOVLIB', '../gov-lib-data')
s = m.std_public()
s['nm'] = s.LBRRY_NM.str.replace(r'\s', '', regex=True)
s = s.drop_duplicates(['시도', '시군구', 'nm'])
s['핵심'] = s.apply(m.core_name, axis=1)
b = pd.read_csv(os.path.join(G, 'data/building/library_building.csv'), encoding='utf-8-sig', dtype=str)
b['LBRRY_NM'] = b['이름']
b['nm'] = b['이름'].str.replace(r'\s', '', regex=True)
b['핵심'] = b.apply(m.core_name, axis=1)
b['y'] = pd.to_numeric(b['사용승인연도'], errors='coerce')


def ok(k):
    return isinstance(k, str) and len(k) >= 4 and k not in m.GENERIC


def best(cands, text):
    hit = []
    for _, r in cands.iterrows():
        for k in (r.nm, r.핵심):
            if ok(k) and k in text:
                hit.append((len(k), r))
    if not hit:
        return None
    return max(hit, key=lambda h: h[0])[1]


p = pd.read_csv(sys.argv[1], encoding='utf-8-sig')
out = []
for _, r in p.iterrows():
    row = {'맞춘도서관': '', '사용승인연도': ''}
    if r['뽑은길'] < 5:
        text = re.sub(r'[\s()\[\]]', '', str(r['공사명']))
        c = s[(s['시도'] == r['시도']) & (s['시군구'] == r['시군구'])]
        h = best(c, text)
        if h is not None:
            row['맞춘도서관'] = h.LBRRY_NM
            bb = b[(b['시도'] == r['시도']) & (b['시군구'] == r['시군구'])]
            hb = bb[(bb.nm == h.nm) | ((bb.핵심 == h.핵심) & bb.핵심.apply(ok).astype(bool))]
            if len(hb):
                row['사용승인연도'] = hb.y.iloc[0]
    out.append(row)
p = pd.concat([p, pd.DataFrame(out)], axis=1)
n = len(p); hit = (p['맞춘도서관'] != '').sum(); age = p['사용승인연도'].astype(str).str.match(r'^\d').sum()
print(f'5억+ 사업 {n}, 표준데이터 도서관에 맞춤 {hit} ({hit/n*100:.1f}%), 그중 건물 나이 붙음 {age} ({age/n*100:.1f}% of 전체)')
y = pd.to_numeric(p['사용승인연도'], errors='coerce')
print('나이 붙은 사업 중 사용승인 1996 이하:', int((y <= 1996).sum()))
old = p[y <= 1996]
print('30년+ 건물로 이어진 5억+ 사업', len(old), '/ 서로 다른 도서관', old[['시도', '시군구', '맞춘도서관']].drop_duplicates().shape[0])
smp = p.sample(30, random_state=22)[['연도', '규모', '공사명', '계약기관', '시군구', '맞춘도서관', '사용승인연도']]
smp.to_csv(sys.argv[2], index=False, encoding='utf-8-sig')
pd.set_option('display.width', 250); pd.set_option('display.max_colwidth', 36)
print(smp.to_string())
