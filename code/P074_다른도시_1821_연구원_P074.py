#!/usr/bin/env python3
"""P074 울산에서 본 꼴이 다른 파일에서도 보이나. 정의: lab/board/P074/정의_1821_연구원_P074.md
원천 모두 공개(culture-files 15037752·15088665·15042117·15039110, 제한 없음). 관 이름 × 값은 찍지 않는다.
쓰기: python3 code/P074_다른도시_1821_연구원_P074.py [culture-files 경로]"""
import sys, json, glob, re
import numpy as np, pandas as pd
R = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/culture-files'

# 1. 파일 찾기
tot = empty = 0; hit = []; eb = 0
for f in sorted(glob.glob(f'{R}/data/*/meta.json')):
    m = json.load(open(f, encoding='utf-8')); tot += 1; t = m.get('자료', '')
    k = [re.sub(r'\s', '', str(x)) for x in (m.get('남긴 칸') or [])]
    if not k:
        empty += 1; eb += bool(re.search('도서|책|장서|자료실|서지|문고', t)); continue
    a = re.search('서명|도서명|책제목|책이름|자료명|표제|ISBN|청구기호|도서제목|국제표준', ' '.join(k)); b = re.search('도서|책|장서|자료실|서지|문고', t)
    d = [x for x in k if re.search('(일|일자|일시|날|날짜|년월|월)$', x) and not re.search('기준|대출|반납|예약|상영|대여|생년|휴관|요일', x)]
    if (a or b) and d: hit.append(f.split('/')[-2])
print(f'[찾기] meta {tot}, 칸이 빈 것 {empty}(제목이 도서 쪽 {eb}), 거름 1 통과 {len(hit)}')

def rd(i):
    d = pd.read_csv(f'{R}/data/{i}/latest.csv.gz', dtype=str, keep_default_na=False, encoding='utf-8-sig')
    n = json.load(open(f'{R}/data/{i}/meta.json', encoding='utf-8'))['건수']; print(f'[재현] {i} 줄 {len(d)} / meta {n} 같음={len(d)==n}'); return d
dt = lambda s: pd.to_datetime(s.str.strip().str[:10], format='%Y-%m-%d', errors='coerce')

def unit(d, y, dec_days=31):
    h = d[d.dt.year == y]; n = h.dt.month.value_counts().reindex(range(1, 13), fill_value=0).values
    nd = np.array([pd.Period(f'{y}-{m}').days_in_month for m in range(1, 13)]); nd[11] = dec_days
    r = n / nd; b = np.median(r[1:11]); p = n / n.sum()
    return dict(y=y, n=int(n.sum()), days=h.dt.normalize().nunique(), p=p, jan=r[0] / b if b else np.nan, dec=r[11] / b if b else np.nan, top=np.sort(p)[-2:].sum())

def show(U, nm, judge=True):
    P = np.vstack([u['p'] for u in U]); N = len(U); j = P[:, 0]; J = np.array([u['jan'] for u in U]); D = np.array([u['dec'] for u in U])
    lo = int((j < 1/12).sum()); mj = np.median(j); md = np.nanmedian(D); d5 = int((D < .5).sum())
    ga = '맞음' if mj < 1/12 and lo >= 2*N/3 else '어긋남' if lo <= N/3 else '갈림'
    da = '어긋남' if md < .5 else '맞음' if md >= 1 and d5 <= N/3 else '갈림'
    print(f"\n== {nm}: 단위 {N}, 권수 {sum(u['n'] for u in U)}")
    print(f"  (가) 1월 몫 가운데 {mj*100:.1f}% ({j.min()*100:.1f}~{j.max()*100:.1f}), 1/12 미만 {lo}/{N}" + (f' → {ga}' if judge else ''))
    print(f"  (다) 12월 비 가운데 {md:.2f} ({np.nanmin(D):.2f}~{np.nanmax(D):.2f}), 0.5 미만 {d5}/{N}, 못 냄 {int(np.isnan(D).sum())}; 12월 몫 가운데 {np.median(P[:,11])*100:.1f}%" + (f' → {da}' if judge else ''))
    print(f"  1월 비 가운데 {np.nanmedian(J):.2f}, 0.5 미만 {int((J<.5).sum())}; 큰 두 달 몫 가운데 {np.median([u['top'] for u in U])*100:.1f}%")
    print('  달별 몫 가운데', np.round(np.median(P, 0)*100, 1), '| 큰 두 달에 든 횟수', np.sum([[k in np.argsort(-r, kind='stable')[:2] for k in range(12)] for r in P], 0))

def fake(U, nm):
    # 7절(값을 본 뒤): 1월 자리에 다른 달을 넣어도 (가) 규칙을 통과하나, 1월은 열두 달 가운데 몇 번째로 적은가
    P = np.vstack([u['p'] for u in U]); lo = (P < 1/12).sum(0); ok = (np.median(P, 0) < 1/12) & (lo >= 2*len(P)/3)
    rk = pd.DataFrame(P).rank(axis=1).values[:, 0]
    print(f'  [7절 가짜 달] {nm}: 1/12 미만 단위 수(1~12월) {lo.tolist()}, (가) 규칙을 통과한 달 {[int(k)+1 for k in np.where(ok)[0]]}; 1월이 적은 순서 {sorted(rk.tolist())}(고르면 평균 6.5), 평균 {rk.mean():.1f}')

def repeat(U, nm):
    M = {u['y']: u['p'] for u in U}; ys = sorted(M); pr = [y for y in ys if y + 1 in M]
    z = {y: (p - p.mean()) / p.std() for y, p in M.items()}; T = {y: np.isin(np.arange(12), np.argsort(-p, kind='stable')[:2]) for y, p in M.items()}
    f = lambda q: (np.median([(z[y][q[y]] * z[y+1][q[y+1]]).mean() for y in pr]), sum((T[y][q[y]] & T[y+1][q[y+1]]).any() for y in pr))
    c, o = f({y: np.arange(12) for y in ys}); rng = np.random.default_rng(74); S = np.array([f({y: rng.permutation(12) for y in ys}) for _ in range(9999)])
    pc, po = (1 + (S[:, 0] >= c - 1e-12).sum()) / 1e4, (1 + (S[:, 1] >= o).sum()) / 1e4
    v = '맞음' if max(pc, po) < .05 else '어긋남' if min(pc, po) >= .05 else '갈림'
    print(f'  (나) {nm} 해 {ys[0]}~{ys[-1]} 짝 {len(pr)}: 상관 가운데 {c:.2f}(섞으면 {np.median(S[:,0]):.2f}, p {pc:.4f}), 큰 두 달 겹침 {o}/{len(pr)}(섞으면 평균 {S[:,1].mean():.1f}, p {po:.4f}) → {v}')

u = rd('15039110'); u = u[(u['매체구분'] == '인쇄자료(책자형)') & u['도서관구분'].str.startswith('M')].assign(d=lambda x: dt(x['등록일'])).dropna(subset='d')
U = [unit(g.d, y) for _, g in u.groupby('도서관구분') for y in range(2019, 2026) if (g.d.dt.year == y).sum() >= 200 and g.d.min() < pd.Timestamp(y, 1, 1)]
show(U, '울산 공공 (가설이 나온 곳, C074-03: 0.15·25·1.21·9)'); fake(U, '울산 공공')

e = rd('15037752'); pub = e['소장처'].str.startswith('이천시립')
def ic(mask, col, dd=31):
    x = e[mask].assign(d=dt(e[col])).dropna(subset='d'); return [unit(g.d, 2025, dd) for _, g in x.groupby('소장처') if (g.d.dt.year == 2025).sum() >= 200]
I = ic(pub, '자관입력일'); show(I, '이천 공공 2025 (본 판)'); fake(I, '이천 공공')
for nm, a in (('마크생성일', (pub, '마크생성일')), ('작은도서관', (~pub, '자관입력일')), ('12월 17일로 나눔', (pub, '자관입력일', 17))): show(ic(*a), '이천 곁 판: ' + nm, False)

h = rd('15088665'); a = rd('15042117')
for nm, s in (('국가유산청 자료실', dt(h['등록일'])), ('안산 행정자료실 도서', dt(a.loc[a['도서타입'] == '도서', '등록일자'])), ('안산 모두(곁 판)', dt(a['등록일자']))):
    s = s.dropna()
    for tn, td in ((200, 24), (100, 12)):
        V = [unit(s, y) for y in range(s.min().year + 1, s.max().year) if (s.dt.year == y).any()]; V = [v for v in V if v['n'] >= tn and v['days'] >= td]
        show(V, f'{nm} 문턱 {tn}줄·{td}일, 해 {[v["y"] for v in V]}', tn == 200); repeat(V, nm)
        if tn == 200: fake(V, nm)

s = dt(rd('15134969')['등록일자']).dropna(); V = [unit(s, y) for y in range(s.min().year + 1, s.max().year)]  # 7-1절
V = [v for v in V if v['n'] >= 200 and v['days'] >= 24]; show(V, f'하남 미사 신규도서(곁 판), 해 {[v["y"] for v in V]}', False); fake(V, '하남')
