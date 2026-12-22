"""검증원 4 (1821): C076-01·02·03 을 공개 원천에서 따로 계산.
쓰는 법: python3 검증_1821_4.py <culture-files 폴더> <gov-lib-data 폴더>"""
import re, sys, io, subprocess
from collections import Counter, defaultdict
import numpy as np, pandas as pd
CF, GL = sys.argv[1], sys.argv[2]
def read(p): return pd.read_csv(p, dtype=str, encoding='utf-8-sig', keep_default_na=False)
def year(s):
    m = re.search(r'(?:19|20)\d\d', s); y = int(m.group()) if m else None
    return y if y and y <= 2026 else None
def price(s):
    s = re.sub(r'[,원\s]', '', s)
    return int(s.split('.')[0]) if re.fullmatch(r'\d+(\.\d*)?', s) else None
NB = re.compile('전자자료|전자책|비디오|DVD|디브이디|녹음자료|오디오|CD-ROM', re.I)
print('== C076-01')
used = {}
for nm, i in (('예산', '15086772'), ('남구', '15060954')):
    t = read(f'{CF}/data/{i}/latest.csv.gz')
    k = ~t['서명'].str.contains(NB)
    if nm == '예산': k &= ~t['청구기호'].str.strip().str.match(r'DV(?![A-Za-z])')
    t['y'] = t['발행년'].map(year); t['p'] = t['가격'].map(price)
    u = t[k & t.y.notna() & t.p.between(1000, 100000)]; used[nm] = u
    print(nm, len(t), len(u))
    for y in (2014, 2015, 2023, 2024):
        v = u[u.y == y].p; print(' ', y, len(v), np.median(v) if len(v) else None)
u = used['예산'].copy(); c = u['청구기호'].str.strip()
u['g'] = np.where(c.str.match(r'[아유](?:\s|\d)'), '어린이', np.where(c.str.match('8'), '문학', np.where(c.str.match(r'\d'), '그밖', '뺌')))
for y in (2014, 2023):
    w = u[u.y == y]; n = w.g.value_counts()
    print(y, {g: (int(n[g]), float(w[w.g == g].p.median())) for g in n.index},
          '어린이 몫: 쓴 줄 전체', round(n['어린이']/len(w)*100, 2), '세 갈래만', round(n['어린이']/(len(w)-n.get('뺌', 0))*100, 2))
t = read(f'{CF}/data/15071671/latest.csv.gz'); t = t[~t['서명'].str.contains(NB)]
d = pd.DataFrame({'b': t['구입년도'].map(year), 'y': t['발행년'].map(year)}).dropna(); e = d.b - d.y
print('강남', len(d), int(e.isin([0, 1]).sum()), round(e.isin([0, 1]).mean()*100, 2))

print('== C076-02')
def ver(c):
    b = subprocess.run(['git', '-C', GL, 'show', c+':data/chongram-lib/list.csv'], capture_output=True, check=True).stdout
    t = pd.read_csv(io.BytesIO(b), dtype=str, encoding='utf-8-sig', keep_default_na=False)
    t['id'] = t.instId.str.strip()
    M = ['operBgtDataPhct', 'bgtAmt', 'lbctCt', 'operBgtEtcOpct']
    for m in M: t[m] = pd.to_numeric(t[m])
    print(len(t), '빈 금액', int(t[M].isna().sum().sum()), '세 칸 합 = 예산금액', int((t.operBgtDataPhct+t.lbctCt+t.operBgtEtcOpct == t.bgtAmt).sum()))
    return t
o, n = ver('56124fd99595f7bb2491706bf463c19e0549af55'), ver('5daeb51fb58412cd68fb0178560600bc48d33626')
print('-- 단위: 두 판을 나누지 않고 그대로')
def once(t): k = Counter(t.id); return t[(t.id != '') & (t.id.map(k) == 1)]
j = once(o).merge(once(n), on='id', suffixes=('_o', '_n')); print('이은 관', len(j))
for m in ('operBgtDataPhct', 'bgtAmt', 'lbctCt', 'operBgtEtcOpct'):
    x = j[(j[m+'_o'] > 0) & (j[m+'_n'] > 0)]; r = x[m+'_n']/x[m+'_o']
    print(m, len(r), '분위 0/1/5/25/50/75/95/99/100', [round(float(v), 2) for v in np.percentile(r, [0, 1, 5, 25, 50, 75, 95, 99, 100])],
          '구간', pd.cut(r, [0, .1, .5, 2, 10, 100, 500, 900, 1100, 2000, 10000, 1e12]).value_counts(sort=False).to_dict())
    for nm, t in (('옛', o), ('새', n)):
        z = t[t[m] > 0][m]; print('  ', nm, '0 아닌', len(z), '가운데', z.median(), '최소', z.min(), '최대', z.max(), '1000의 배수', int((z % 1000 == 0).sum()))
MM = ('operBgtDataPhct', 'bgtAmt')
for m in MM: n[m] = n[m]/1000; j[m+'_n'] = j[m+'_n']/1000
def cnt(a, b):
    N = len(a); f = lambda s: (int(s.sum()), round(s.mean()*100, 2))
    return N, '는', f(b > a), '같', f(b == a), '준', f(b < a), '10%넘게', f((a-b)*10 > a+1e-9)
x = j[(j.operBgtDataPhct_o > 0) & (j.operBgtDataPhct_n > 0)].copy()
print(cnt(x.operBgtDataPhct_o, x.operBgtDataPhct_n))
for g, w in x.groupby('lbrryFndnMnbdNm_n'): print(g, cnt(w.operBgtDataPhct_o, w.operBgtDataPhct_n))
G = ['sggCd', 'lbrryFndnMnbdNm']
s = pd.concat([o.groupby(G).operBgtDataPhct.sum().rename('a'), n.groupby(G).operBgtDataPhct.sum().rename('b')], axis=1)
print('묶음 모두', len(s), '두 판에 다 있음', len(s.dropna())); s = s.dropna(); print('  다 있음', cnt(s.a, s.b)); s = s[(s.a > 0) & (s.b > 0)]; print('  0 뺌', cnt(s.a, s.b))
A, B = o.operBgtDataPhct.sum(), n.operBgtDataPhct.sum(); print('모든 줄 합 변화 %', round((B/A-1)*100, 3))
print('이은 관 합 변화 % (1140 / 0 뺌)', round((j.operBgtDataPhct_n.sum()/j.operBgtDataPhct_o.sum()-1)*100, 3), round((x.operBgtDataPhct_n.sum()/x.operBgtDataPhct_o.sum()-1)*100, 3))
q = read(f'{GL}/data/indicators/by_sigungu_2024.csv'); q = q[q['지표id'] == 'acq_pc']; q = {(a, b): float(v) for a, b, v in zip(q['시도'], q['시군구'], q['분자']) if v != ''}
SD = {'서울': '서울', '부산': '부산', '대구': '대구', '인천': '인천', '광주': '광주', '대전': '대전', '울산': '울산', '세종': '세종', '경기': '경기', '강원': '강원', '충청북': '충북', '충청남': '충남', '전라북': '전북', '전북': '전북', '전라남': '전남', '경상북': '경북', '경상남': '경남', '제주': '제주'}
def key(a):
    p = a.split(); sd = next((v for k, v in SD.items() if p[0].startswith(k)), None)
    return (sd, '세종시' if sd == '세종' else p[1])
z = n.assign(k=n.instAddr.map(key)).groupby('k').operBgtDataPhct.sum().to_dict()
b = [k for k in z if k in q]; same = [k for k in b if z[k] == q[k]]
print('시군구 맞댐', len(b), '같음', len(same), '1천원 안', sum(abs(z[k]-q[k]) <= 1 for k in b), '다름', [k for k in b if k not in same][:12])
print('짝 없음', [k for k in z if k not in q], [k for k in q if k not in z])

print('== C076-03')
r0, r1 = x.operBgtDataPhct_o/x.bgtAmt_o, x.operBgtDataPhct_n/x.bgtAmt_n
print('몫 가운데', round(r0.median()*100, 3), round(r1.median()*100, 3), '준 관', int((x.operBgtDataPhct_n*x.bgtAmt_o < x.operBgtDataPhct_o*x.bgtAmt_n).sum()))
w = n[n.bgtAmt > 0]; print(len(w), np.percentile(w.operBgtDataPhct/w.bgtAmt*100, [25, 50, 75]).round(3))
for a, b_, y in ((13000, 15000, 9), (11000, 17000, 8)):
    g = (b_/a)**(1/y)-1; m = x.operBgtDataPhct_n >= x.operBgtDataPhct_o*(1+g); print(round(g*100, 3), int(m.sum()), round(m.mean()*100, 2))

print('== 덧붙임')
k2 = lambda a: (key(a)[0], a.split()[1])
z2 = n.assign(k=n.instAddr.map(k2)).groupby('k').operBgtDataPhct.sum().to_dict(); b2 = [k for k in z2 if k in q]
print('주소 첫 두 낱말 글자 그대로(세종 안 묶음): 맞댐', len(b2), '같음', sum(z2[k] == q[k] for k in b2))
za, qa = sum(v for k, v in z.items() if k[0] == '인천'), sum(v for k, v in q.items() if k[0] == '인천'); print('인천 통째 같음', za == qa)
for m in MM:
    r = j[(j[m+'_o'] > 0) & (j[m+'_n'] > 0)]; r = r[m+'_n']*1000/r[m+'_o']
    print(m, '비가 꼭 1000인 관', int((r == 1000).sum()), '100 아래', int((r < 100).sum()), '10000 위', int((r > 10000).sum()), '30 아래', int((r < 30).sum()))
e = x.assign(r=x.operBgtDataPhct_n/x.operBgtDataPhct_o, R=x.bgtAmt_n/x.bgtAmt_o, L=x.lbctCt_n/1000/x.lbctCt_o)
print('자료구입비 비 끝 관(÷1000 뒤): 자료·예산금액·인건비 비', e[(e.r < .1) | (e.r > 10)][['r', 'R', 'L']].round(3).values.tolist())
ids = set(j.id)
for nm, t in (('옛', o), ('새(÷1000)', n)):
    w = t[~t.id.isin(ids) & (t.operBgtDataPhct > 0)].operBgtDataPhct; print('안 이은 줄', nm, len(w), '최소/가운데/최대', w.min(), w.median(), w.max())
