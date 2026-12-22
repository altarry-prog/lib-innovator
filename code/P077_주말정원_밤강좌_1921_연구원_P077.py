#!/usr/bin/env python3
"""P077 둘째 바퀴: (1) 광주 서구 '승인+대기가 정원 넘음'의 주말·평일 낮 차이를 대상·정원 띠 안에서 다시,
(2) 평일 18시 뒤에 시작하는 강좌의 몫과 대상(다섯 도시), (3) C077-02 의 줄 수.
정의: lab/board/P077/정의_1921_연구원_P077.md (원천은 모두 공개, 이용조건 "제한 없음")
쓰는 법: python3 code/P077_주말정원_밤강좌_1921_연구원_P077.py [culture-files 폴더]
강좌·관 이름은 찍지 않는다(되풀이 강좌를 묶을 때만 쓴다)."""
import importlib.util, os, random, re
from collections import Counter, defaultdict
from datetime import date
from math import comb

길 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "P077_강좌접수_1821_연구원_P077.py")
s = importlib.util.spec_from_file_location("앞", 길); 앞 = importlib.util.module_from_spec(s); s.loader.exec_module(앞)
씨앗, 번 = 77, 100_000


def 띠(n):
    return "1~10" if n <= 10 else "11~19" if n < 20 else "20~29" if n < 30 else "30 이상"


def 열쇠(이름):
    k = re.sub(r"\([^)]*\)|\[[^\]]*\]", "", 이름)
    return re.sub(r"[^가-힣A-Za-z]", "", k) or 이름


def 정확(칸들):
    """층마다 초기하분포, 합의 분포를 겹쳐 양쪽 p."""
    분포, 기대 = {0: 1.0}, 0
    관측 = sum(v[0] for v in 칸들)
    for a, n, b, m in 칸들:
        K, N = a + b, n + m
        기대 += n * K / N
        새 = defaultdict(float)
        for x, p in 분포.items():
            for i in range(max(0, K - m), min(n, K) + 1):
                새[x + i] += p * comb(K, i) * comb(N - K, n - i) / comb(N, n)
        분포 = 새
    return 관측, 기대, sum(p for x, p in 분포.items() if abs(x - 기대) >= abs(관측 - 기대) - 1e-9)


def 순열(층):
    """층: [(값, 주말인가)] 목록들. 셈 = 층마다 (주말 값의 합 - 주말 수 × 층 평균)을 더한 것."""
    r = random.Random(씨앗)
    평 = [sum(y for y, _ in g) / len(g) for g in 층]
    셈 = lambda gg: sum(sum(y - m for y, w in g if w) for g, m in zip(gg, 평))
    T = 셈(층); 큼 = 0
    for _ in range(번):
        t = 0
        for g, m in zip(층, 평):
            k = sum(w for _, w in g)
            t += sum(r.sample([y for y, _ in g], k)) - k * m
        큼 += abs(t) >= abs(T) - 1e-9
    return T, (큼 + 1) / (번 + 1)


def 하나(라벨, G, f, key):
    c, 층 = defaultdict(lambda: [0, 0, 0, 0]), defaultdict(list)
    for x in G:
        i = 0 if x["때"] == "주말" else 2
        c[key(x)][i] += f(x); c[key(x)][i + 1] += 1
    쓸 = {k for k, v in c.items() if v[1] and v[3]}
    print(f"\n  <{라벨}> 두 쪽이 다 있는 층 {len(쓸)}: 주말 {sum(c[k][1] for k in 쓸)}줄·평일 낮 {sum(c[k][3] for k in 쓸)}줄")
    for k in sorted(c, key=str):
        v = c[k]; print("   ", k, f"주말 {v[0]}/{v[1]}, 평일 낮 {v[2]}/{v[3]}", "" if k in 쓸 else "(한쪽만)")
    o, e, p = 정확([c[k] for k in 쓸])
    for x in G:
        if key(x) in 쓸:
            층[key(x)].append((f(x), x["때"] == "주말"))
    print(f"    줄 단위: 주말 넘음 {o}, 섞었을 때 기대 {e:.1f}, 정확 p {p:.4f}, 순열 p {순열([층[k] for k in sorted(층, key=str)])[1]:.4f}")
    묶 = defaultdict(list)
    for x in G:
        묶[(key(x), x["때"], 열쇠(x["강"]))].append(f(x))
    층 = defaultdict(list)
    for (k, w, _), y in sorted(묶.items(), key=str):
        층[k].append((sum(y) / len(y), w == "주말"))
    층 = {k: g for k, g in 층.items() if {w for _, w in g} == {True, False}}
    print(f"    강좌 묶음 단위: 주말 {sum(w for g in 층.values() for _, w in g)}묶음·평일 낮 {sum(not w for g in 층.values() for _, w in g)}묶음, 순열 p {순열([층[k] for k in sorted(층, key=str)])[1]:.4f}")
    for k in sorted(층, key=str):
        g = 층[k]; a = [y for y, w in g if w]; b = [y for y, w in g if not w]
        print(f"      {k}: 묶음 평균 주말 {sum(a)/len(a):.3f}({len(a)}) 평일 낮 {sum(b)/len(b):.3f}({len(b)})")


def main():
    모음 = 앞.만들기()
    n = lambda x, k: 앞.수(x["r"][k])
    print("\n[1] 광주 서구")
    창 = [x for x in 모음["광주 서구"] if x["s"] >= date(2026, 1, 1) and x["e"] <= date(2026, 9, 16) and x["정"]]
    f = lambda x: int(n(x, "승인인원") + n(x, "대기인원") > x["정"])
    G = [x for x in 창 if x["때"] in ("주말", "평일 낮")]
    하루 = lambda x: 앞.날(x["r"]["강좌기간종료일"]) == x["t"]
    print(f"  재현: {len(창)}줄, 넘음 {sum(map(f, 창))}, 주말 {sum(f(x) for x in G if x['때']=='주말')}/{sum(x['때']=='주말' for x in G)}, 평일 낮 {sum(f(x) for x in G if x['때']!='주말')}/{sum(x['때']!='주말' for x in G)}")
    print("  첫날=끝날인 줄", {k: (sum(하루(x) for x in G if x["때"] == k), sum(x["때"] == k for x in G)) for k in ("주말", "평일 낮")})
    하나("층 없음", G, f, lambda x: "모두")
    하나("대상", G, f, lambda x: x["대"])
    하나("대상×정원 띠", G, f, lambda x: (x["대"], 띠(x["정"])))
    하나("대상×정원 띠, 아이만", [x for x in G if x["대"] == "아이"], f, lambda x: (x["대"], 띠(x["정"])))
    하나("대상×정원 띠, 아이 빼고", [x for x in G if x["대"] != "아이"], f, lambda x: (x["대"], 띠(x["정"])))
    하나("대상×정원 띠×하루짜리", G, f, lambda x: (x["대"], 띠(x["정"]), "하루" if 하루(x) else "여러 날"))
    하나("흔들기: 정원 수 그대로", G, f, lambda x: (x["대"], x["정"]))
    하나("흔들기: 섞임·누구나 30 이상 층을 뺌", [x for x in G if not (x["대"] == "섞임·누구나" and x["정"] >= 30)], f, lambda x: (x["대"], 띠(x["정"])))
    a = Counter(열쇠(x["강"]) for x in G if x["대"] == "아이" and x["때"] == "주말" and 띠(x["정"]) == "11~19")
    print("\n  아이 11~19 주말 24줄의 강좌 묶음 크기", sorted(a.values(), reverse=True))

    print("\n[2] 평일 18시 뒤")
    칸 = {"광주 서구": None, "세종": "강좌 시작시간", "의왕": "교육시작시간", "용인": "강좌시작시간", "부산 동래구": "시작시간"}
    for 이름, k in 칸.items():
        v = [x for x in 모음[이름] if not x["시험"] and x["t"] and x["t"].year >= 2022 and not (이름 == "용인" and x["정"] == 1)]
        시 = lambda x: 앞.수(x["r"]["강좌시작시간(시)"]) or 0 if k is None else int(m[1]) if (m := re.search(r"(\d{1,2}):\d{2}", x["r"][k] or "")) else 0
        w = [x for x in v if x["때"] != "모름"]; c = Counter(x["때"] for x in w); 평 = c["평일 낮"] + c["평일 18시 뒤"]; 밤 = c["평일 18시 뒤"]
        print(f"  {이름}: {len(v)}줄, 모름 {len(v)-len(w)}, 밤 {밤}/{len(w)}={100*밤/len(w):.1f}%, 평일만 {밤}/{평}={100*밤/평:.1f}% | 해 {min(x['t'].year for x in v)}~{max(x['t'].year for x in v)}")
        for 문 in (17, 19):
            q = sum(x["t"].weekday() < 5 and 시(x) >= 문 for x in w); print(f"    {문}시 뒤로 바꾸면 {q}/{len(w)}={100*q/len(w):.1f}%", end="")
        print("\n    해마다", {y: f"{sum(x['때']=='평일 18시 뒤' for x in w if x['t'].year==y)}/{sum(x['t'].year==y for x in w)}" for y in sorted({x['t'].year for x in w})})
        for 때 in ("평일 18시 뒤", "평일 낮", "주말"):
            d = Counter(x["대"] for x in w if x["때"] == 때); print(f"    {때} 대상", dict(d), f"아이 {100*d['아이']/c[때]:.1f}% 성인 {100*d['성인']/c[때]:.1f}%")
        for 대 in ("성인", "아이"):
            d = Counter(x["때"] for x in w if x["대"] == 대); N = sum(d.values())
            print(f"    {대} 강좌 {N}줄:", {t: f"{d[t]}({100*d[t]/N:.1f}%)" for t in ("평일 낮", "평일 18시 뒤", "주말")})
        print("    밤 강좌 묶음 수(되풀이 접음)", len({열쇠(x["강"]) for x in w if x["때"] == "평일 18시 뒤"}))

    print("\n[3] C077-02 줄 수")
    for 이름 in ("광주 서구", "의왕", "용인", "세종"):
        v = 모음[이름]; a0 = len(v); v = [x for x in v if not x["시험"]]; a1 = len(v)
        빈 = sum(x["t"] is None for x in v); v = [x for x in v if x["t"] and x["t"].year >= 2022]; a2 = len(v)
        if 이름 == "용인": v = [x for x in v if x["정"] != 1]
        a3 = len(v); g = [x for x in v if x["s"] and x["e"]]
        ㄱ = sum(x["e"] < x["s"] for x in g); ㄴ = sum(x["t"] < x["s"] for x in g); 둘 = sum(x["e"] < x["s"] and x["t"] < x["s"] for x in g)
        print(f"  {이름}: 모두 {a0} → 시험 뺌 {a1}(강좌 시작 빈칸 {빈}) → 2022년 뒤 {a2} → 정원 1 뺌 {a3} → 접수 날짜 둘 다 있음 {len(g)} → 끝<시작 {ㄱ}, 강좌<접수 시작 {ㄴ}, 둘 다 {둘} → {len(g)-ㄱ-ㄴ+둘}")


if __name__ == "__main__":
    main()
