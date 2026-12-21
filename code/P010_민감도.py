#!/usr/bin/env python3
"""P010 점수표 민감도: 가중치를 바꿔도 상위 곳·부천 순위가 얼마나 흔들리나.
쓰는 법: python3 -I code/P010_민감도.py <점수표 csv>   (입력은 P010_확산점수표_v2.py 출력)
방식: 합계를 가중합으로 바꿔 상위 N(기본 현재 합계 7.0 이상 곳 수)의 겹침·부천 순위·순위상관(스피어만)을 본다.
"""
import sys
import pandas as pd

d = pd.read_csv(sys.argv[1])
A = [c for c in d.columns if c[0] == "A" and c[1].isdigit()]
base = d[A].sum(axis=1).round(3)
N = int((base >= 7 - 1e-9).sum())


def topset(x):  # 동점은 모두 포함(순서 우연 방지)
    thr = sorted(x, reverse=True)[N - 1]
    return set(x.index[x >= thr - 1e-9])


top_base = topset(base)
bz = d.index[(d.시도 == "경기도") & (d.시군구 == "부천시")][0]
schemes = {
    "현재(동일 1점씩)": dict.fromkeys(A, 1.0),
    "A7·A8 뺀 6항목(근사 항목 제외)": {a: (0.0 if a[:2] in ("A7", "A8") else 1.0) for a in A},
    "위치·작은도서관 2배(지도에 직결)": {a: (2.0 if a[:2] in ("A1", "A6") else 1.0) for a in A},
    "기본 5항목(A1~A5)만": {a: (1.0 if a[:2] in ("A1", "A2", "A3", "A4", "A5") else 0.0) for a in A},
    "프로그램·건물 2배": {a: (2.0 if a[:2] in ("A7", "A8") else 1.0) for a in A},
}
print(f"기준: 시군구 {len(d)}곳, 현재 합계 7.0 이상 {N}곳, 부천 현재 {base[bz]} (전국 {int(base.rank(ascending=False, method='min')[bz])}위)")
for name, w in schemes.items():
    s = sum(d[a] * w[a] for a in A) / sum(w.values()) * 8   # 0~8 로 맞춤
    top = topset(s)
    rho = base.rank().corr(s.rank())
    r = int(s.rank(ascending=False, method="min")[bz])
    print(f"{name}: 상위{N}(동점 포함 {len(top)}곳) 겹침 {len(top & top_base)} · 부천 점수 {s[bz]:.3f} {r}위 · 순위상관 {rho:.3f}")
