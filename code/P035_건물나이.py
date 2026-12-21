"""P035/P026 건물 나이 분포 — gov-lib-data data/building/library_building.csv
쓰는 법: GOVLIB=<gov-lib-data 경로> python3 code/P035_건물나이.py
규칙
- 기준 연도 2026. '30년 이상' = 사용승인연도 <= 1996 (경과연수 = 2026 - 사용승인연도 >= 30).
- 한 도서관에 한 줄(수집기가 이미 한 건물을 골라 둠, 칸 '건물 고른 방법').
  넓은판: 사용승인연도가 있는 모든 줄.
  엄격판: '건물 고른 방법'이 '건물 이름' 또는 '주용도' 이고 '(면적 안 맞음, 확인)' 이 붙지 않은 줄.
- 분모 = 판에 든 줄 수(붙지 않은 도서관은 모름, 전국 1,328관 중 붙은 것만).
"""
import os, sys
import pandas as pd
G = os.environ.get('GOVLIB', '../gov-lib-data')
b = pd.read_csv(os.path.join(G, 'data/building/library_building.csv'), encoding='utf-8-sig', dtype=str)
b['y'] = pd.to_numeric(b['사용승인연도'], errors='coerce')
wide = b[b.y.notna()].copy()
strict = wide[wide['건물 고른 방법'].isin(['건물 이름', '주용도'])].copy()
out = []
for name, d in [('넓은판', wide), ('엄격판', strict)]:
    d = d.assign(old=d.y <= 1996)
    print(f'== {name}: 줄 {len(d)}, 30년 이상 {d.old.sum()} ({d.old.mean()*100:.1f}%)')
    bins = pd.cut(2026 - d.y, [-1, 9, 19, 29, 39, 200], labels=['0-9', '10-19', '20-29', '30-39', '40+'])
    print('  나이대:', bins.value_counts().sort_index().to_dict())
    t = d.groupby('시도').agg(줄=('old', 'size'), 삼십년이상=('old', 'sum'))
    t['비율%'] = (t['삼십년이상'] / t['줄'] * 100).round(1)
    print(t.sort_values('비율%', ascending=False).to_string())
    bc = d[d['시군구'].str.contains('부천', na=False)]
    print('  부천:', len(bc), '관 중 30년 이상', int(bc.old.sum()), bc[bc.old]['이름'].tolist())
    if len(sys.argv) > 1:
        t.to_csv(os.path.join(sys.argv[1], f'P035_건물나이_시도_{name}.csv'), encoding='utf-8-sig')
print('나이 없는 줄:', b.y.isna().sum(), ' 경과연수 칸 = 2026-사용승인연도 일치:',
      int((pd.to_numeric(wide['경과연수']) == 2026 - wide.y).sum()), '/', len(wide))
