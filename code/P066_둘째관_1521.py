#!/usr/bin/env python3
"""P066 셋째 바퀴 — 같은 책을 둘째 관이 신청받는 것은 며칠 뒤인가. 정의: lab/board/P066/정의_1521.md
사용: python3 code/P066_둘째관_1521.py [culture-files 경로]   (numpy 필요. 제목·관별 값은 찍지 않음)
"""
import csv, gzip, importlib.util, random, sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path
import numpy as np

여기 = Path(__file__).resolve().parent
저장 = sys.argv[1] if len(sys.argv) > 1 else str(여기.parent.parent / "culture-files")
sys.argv = [sys.argv[0], 저장]
_s = importlib.util.spec_from_file_location("p1421", 여기 / "P067_둘째_1421.py")
둘째판 = importlib.util.module_from_spec(_s); _s.loader.exec_module(둘째판)
옛 = 둘째판.옛
서 = lambda y, m=1, d=1: date(y, m, d).toordinal()
끝날 = 서(2026, 9, 8)


def 첫둘(책, 관, 날, 관수, 책수):
    """책마다 관별 첫날 → d1, d2(없으면 -1), 관별 첫날 정렬 배열"""
    o = np.lexsort((관, 날, 책)); b, g, t = 책[o], 관[o], 날[o]
    _, i = np.unique(b.astype(np.int64) * 관수 + g, return_index=True)   # (책,관) 마다 가장 이른 줄
    i.sort(); b, g, t = b[i], g[i], t[i]
    시작 = np.searchsorted(b, np.arange(책수)); 다음 = np.append(시작[1:], len(b))
    d1 = np.where(다음 > 시작, t[np.minimum(시작, len(t) - 1)], -1)
    d2 = np.where(다음 - 시작 >= 2, t[np.minimum(시작 + 1, len(t) - 1)], -1)
    return d1, d2, (시작, 다음, g, t)


def 분위(x, qs=(.25, .5, .75)):
    x = np.sort(x); return [int(x[int(np.ceil(q * len(x))) - 1]) for q in qs]


def 요약(d1, d2, 부터=서(2020), 창=365, 까지=None):
    까지 = 까지 or 끝날 - (창 or 0)
    볼 = (d1 >= 부터) & (d1 <= 까지); n = int(볼.sum())
    gap = (d2 - d1)[볼 & (d2 >= 0)]
    if 창: gap = gap[gap <= 창]
    r = dict(볼책=n, 둘째=len(gap), 둘째_pct=len(gap) / n * 100, 사분위=분위(gap))
    for k in (0, 7, 30, 90): r[f"{k}일"] = (int((gap <= k).sum()), (gap <= k).mean() * 100, (gap <= k).sum() / n * 100)
    return r


def 찍기(이름, r):
    print(이름, f"볼 책 {r['볼책']:,} 둘째 {r['둘째']:,} ({r['둘째_pct']:.4f}%) 사분위 {r['사분위']}",
          " ".join(f"≤{k}일 {r[f'{k}일'][0]:,} {r[f'{k}일'][1]:.4f}/{r[f'{k}일'][2]:.4f}" for k in (0, 7, 30, 90)))


def main():
    갈래 = {x["도서관명"]: x for x in csv.DictReader(open(옛.게시 / "관갈래.csv", encoding="utf-8"))}
    공공 = {g for g, x in 갈래.items() if x["갈래"] == "공공"}
    기, 출, 행, 줄수 = {}, {}, [], 0
    for x in csv.DictReader(gzip.open(옛.자료, "rt", encoding="utf-8-sig", newline="")):
        줄수 += 1
        t, p, g = x["서명"], x["출판사"] or "", x["도서관명"]
        if not t.strip() or 옛.취소.search(t) or g not in 공공: continue
        if t not in 기: 기[t] = 옛.서명열쇠(t)
        if p not in 출: 출[p] = 옛.출판열쇠(p)
        행.append((date.fromisoformat(x["신청일자"][:10]).toordinal(), g, tuple(a + "\t" + b for a, b in zip(기[t], 출[p]))))
    print("줄", 줄수, "공공 대상 줄", len(행), "첫날·끝날", date.fromordinal(min(h[0] for h in 행)), date.fromordinal(max(h[0] for h in 행)))

    print("\n== 재현")
    구 = {g: x["구군"] for g, x in 갈래.items()}
    해별 = defaultdict(list)
    for d, g, k in 행: 해별[date.fromordinal(d).year].append((k[1], g))
    있 = defaultdict(set)
    for y in range(2020, 2026):
        for _, g in 해별[y]: 있[g].add(y)
    늘 = {g for g, v in 있.items() if len(v) == 6}
    풀 = {y: [z for z in 해별[y] if z[1] in 늘] for y in range(2020, 2026)}; N = min(map(len, 풀.values()))
    for y in range(2020, 2026):
        r, 관들 = 옛.재기(해별[y])
        D = sum(len({구[g] for g in s}) for s in 관들.values()); M = sum(map(len, 관들.values()))
        print(y, f"2관+ {r['이관이상']}/{r['고유책']} {r['이관이상_pct']:.4f} · 셈식({len(늘)}관,{N}) {둘째판.셈식(풀[y])(N):.4f} · 거듭 {M-r['고유책']} = 안 {M-D} + 넘음 {D-r['고유책']}")

    관목 = sorted({g for _, g, _ in 행}); 관번 = {g: i for i, g in enumerate(관목)}; G = len(관목)
    날 = np.array([h[0] for h in 행]); 관 = np.array([관번[h[1]] for h in 행])
    def 책번(j):
        번 = {}; return np.array([번.setdefault(h[2][j], len(번)) for h in 행])
    print("\n== 4절 (몫 = 둘째 관 있는 책 분모 / 볼 책 분모)")
    for j, 이름 in ((1, "가운데"), (0, "엄격"), (2, "넓은")):
        책 = 책번(j); d1, d2, 짜임 = 첫둘(책, 관, 날, G, 책.max() + 1)
        찍기(이름, 요약(d1, d2))
        if j == 1: 본 = (책, d1, d2, 짜임)
    책, d1, d2, (시작, 다음, g, t) = 본
    찍기("  d1 2021~", 요약(d1, d2, 서(2021)))
    찍기("  창 180", 요약(d1, d2, 창=180)); 찍기("  창 730", 요약(d1, d2, 창=730))
    찍기("  창 없음(d1≤2025-09-08)", 요약(d1, d2, 창=None, 까지=끝날 - 365))
    for y in range(2020, 2026): 찍기(f"  해 {y}", 요약(d1, d2, 서(y), 까지=min(서(y + 1) - 1, 끝날 - 365)))
    해 = np.array([date.fromordinal(int(v)).year for v in 날])
    묶 = defaultdict(list)
    for i in range(len(행)): 묶[(관목[관[i]], int(해[i]))].append(i)
    rng = random.Random(66); 모 = []
    for _ in range(20):
        새 = 날.copy()
        for k in sorted(묶):
            v = [int(날[i]) for i in 묶[k]]; rng.shuffle(v); 새[묶[k]] = v
        a, b, _x = 첫둘(책, 관, 새, G, 책.max() + 1); 모.append(요약(a, b))
    print("날짜 섞기 20번 평균: 둘째", np.mean([r["둘째_pct"] for r in 모]), "사분위", np.mean([r["사분위"] for r in 모], axis=0), "가운데 값 범위", min(r["사분위"][1] for r in 모), max(r["사분위"][1] for r in 모),
          {k: [round(float(v), 4) for v in np.mean([r[f"{k}일"][1:] for r in 모], axis=0)] for k in (0, 7, 30, 90)})

    print("\n== 5절 구·군 안/밖")
    W = np.zeros((G, G, 366)); 겹날 = 0
    for b in np.nonzero((d1 >= 서(2020)) & (d1 <= 끝날 - 365) & (d2 >= 0) & (d2 - d1 <= 365))[0]:
        gg, tt = g[시작[b]:다음[b]], t[시작[b]:다음[b]]
        첫 = gg[tt == d1[b]]
        짝 = [(x, y) for i, x in enumerate(첫) for y in 첫[i + 1:]] if len(첫) > 1 else [(첫[0], y) for y in gg[tt == d2[b]]]
        겹날 += len(짝) > 1
        for x, y in 짝: W[x, y, d2[b] - d1[b]] += 1 / len(짝)
    def 가름(표):
        표 = np.array(표); 같 = 표[:, None] == 표[None, :]
        r = []
        for m in (같, ~같):
            h = W[m].sum(0); c = np.cumsum(h); s = c[-1]
            r.append((s, [int(np.searchsorted(c, q * s - 1e-9)) for q in (.25, .5, .75)], [c[k] / s * 100 for k in (0, 7, 30, 90)]))
        return r
    표 = [구[x] for x in 관목]; 안, 밖 = 가름(표); 전 = 안[0] + 밖[0]
    print("관", G, "구군", len(set(표)), "책", round(전, 6), "짝이 여럿인 책", 겹날)
    for 이름, r in (("안", 안), ("밖", 밖)): print(이름, f"무게 {r[0]:.4f} ({r[0]/전*100:.4f}%) 사분위 {r[1]} ≤0/7/30/90일", [round(float(v), 4) for v in r[2]])
    rng = random.Random(67); 모 = []
    for _ in range(1000):
        rng.shuffle(표); a, b = 가름(표); 모.append((a[0] / 전 * 100, a[1][1], b[1][1], a[1][1] - b[1][1], a[2][2] - b[2][2]))
    참 = (안[0] / 전 * 100, 안[1][1], 밖[1][1], 안[1][1] - 밖[1][1], 안[2][2] - 밖[2][2])
    for i, 이름 in enumerate(("안 몫", "안 가운데", "밖 가운데", "가운데 차", "30일 몫 차")):
        q = sorted(m[i] for m in 모); print(f"  섞기 {이름}: 참 {참[i]:.4f} 평균 {sum(q)/1000:.4f} ({q[24]:.4f}~{q[974]:.4f}) 이상 {sum(v>=참[i] for v in q)} 이하 {sum(v<=참[i] for v in q)}")

    print("\n== 6절 첫 신청이 든 달 (d1 2021~2024)")
    볼 = np.nonzero((d1 >= 서(2021)) & (d1 < 서(2025)))[0]
    달 = np.array([date.fromordinal(int(v)).month for v in d1[볼]]); 연 = np.array([date.fromordinal(int(v)).year for v in d1[볼]])
    gap = np.where(d2[볼] >= 0, d2[볼] - d1[볼], 10**6)
    def 한줄(이름, m):
        x = gap[m]; print(이름, f"책 {len(x):,} 30일 {int((x<=30).sum()):,} {(x<=30).mean()*100:.4f} 90일 {int((x<=90).sum()):,} {(x<=90).mean()*100:.4f} 365일 {(x<=365).mean()*100:.4f} 가운데 {분위(x[x<=365])[1]}")
    for m in range(1, 13): 한줄(f"{m}월", 달 == m)
    한줄("1~9월", 달 <= 9); 한줄("10~12월", 달 >= 10)
    for y in range(2021, 2025): 한줄(f"{y} 1~9월", (연 == y) & (달 <= 9)); 한줄(f"{y} 10~12월", (연 == y) & (달 >= 10))


if __name__ == "__main__":
    main()
