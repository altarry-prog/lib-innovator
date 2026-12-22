#!/usr/bin/env python3
"""P105 쉬는 작은도서관 미리 알림 — 쉬운 방법 바닥선만 잰다(해법 아님).
정의: 출품/시연/작은도서관-미리-알림/시험.md 2~4절·7절.
쓰기: python3 -I code/P105_바닥선.py <자료 폴더>   (안에 2022/, 2024/ 가 있는 libsta_small 폴더)
자료는 비공개 보관본이다. 나온 숫자는 저장소에 싣지 않는다(이용조건 "확인 필요"). 파일로 저장하지 않고 화면에만 찍는다.
"""
import csv, glob, hashlib, math, os, random, statistics as st, sys
from collections import defaultdict

def h(s): return hashlib.sha256(("P105|" + s).encode()).hexdigest()
def 수(v):
    try: return float(str(v).replace(",", ""))
    except ValueError: return 0.0

def 읽기(폴더, 해, 열쇠):
    표 = {}
    for f in sorted(glob.glob(os.path.join(폴더, str(해), "*.csv"))):
        with open(f, encoding="utf-8-sig", newline="") as fp:
            for r in csv.DictReader(fp):
                r["_곳"] = os.path.basename(f)[:-4]
                표.setdefault(r[열쇠], r)
    return 표

대출, 이용, 예산 = "연간도서대출권수", "이용자수_연간총이용자수", "작년한해도서관예산현황_합계"

def main(폴더):
    a, b = 읽기(폴더, 2022, "번호"), 읽기(폴더, 2024, "도서관일련번호")
    print("관 수", len(a), len(b))
    빠짐 = {k for k in a if k not in b}
    영 = {k for k in a if k in b and 수(b[k]["연간대출도서수"]) == 0 and 수(b[k]["연간평균이용자수"]) == 0}
    멈춤 = 빠짐 | 영
    되돌아옴 = [k for k in b if k not in a and 수(b[k]["개관년도"]) <= 2021]
    새로 = [k for k in b if k not in a]
    print("빠짐", len(빠짐), "실적0", len(영), "멈춤 비율 %.4f" % (len(멈춤) / len(a)))
    print("2024에만", len(새로), "되돌아온 것으로 보임", len(되돌아옴), "빠짐의 %.3f" % (len(되돌아옴) / len(빠짐)))
    시험 = [k for k in a if int(h(a[k]["_곳"])[:8], 16) % 2 == 0]
    print("시험 몫", len(시험), "시군구", len({a[k]["_곳"] for k in 시험}), "정답", sum(k in 멈춤 for k in 시험))

    def 묶기(ks):
        g = defaultdict(list)
        for k in ks: g[a[k]["지역"]].append(k)
        return g
    def 짚기(ks, 열쇠):
        out = set()
        for ks2 in 묶기(ks).values():
            out |= set(sorted(ks2, key=열쇠)[:math.ceil(len(ks2) / 10)])
        return out
    def 재기(ks, 정답, 말):
        g = 묶기(ks); q = {s: math.ceil(len(v) / 10) for s, v in g.items()}; Q = sum(q.values())
        n = {s: sum(k in 정답 for k in v) for s, v in g.items()}
        r = {"무작위": sum(q[s] * n[s] / len(g[s]) for s in g) / Q,
             "가장 좋을 때": sum(min(q[s], n[s]) for s in g) / Q}
        for 이름, 칸 in (("대출 적은 순", 대출), ("이용자 적은 순", 이용), ("예산 적은 순", 예산)):
            p = 짚기(ks, lambda k: (수(a[k][칸]), h(k)))
            r[이름] = len(p & 정답) / len(p)
        print(말, "짚는 수", Q, "정답", sum(n.values()), {k: round(v, 4) for k, v in r.items()})
        return r
    r = 재기(시험, 멈춤, "[시험 몫·멈춤]")
    재기(시험, 빠짐, "[시험 몫·빠짐만]")
    나은 = max(r["대출 적은 순"], r["이용자 적은 순"], r["예산 적은 순"])
    print("남은 자리 %.4f" % (r["가장 좋을 때"] - 나은), "무작위의 몇 배 %.2f" % (나은 / r["무작위"]))
    # 멀쩡해 보이던 곳
    멀쩡 = 0; 정답수 = 0; 끊 = 0
    for ks in 묶기(시험).values():
        m1, m2 = st.median(수(a[k][대출]) for k in ks), st.median(수(a[k][이용]) for k in ks)
        for k in ks:
            if k in 멈춤:
                정답수 += 1; 멀쩡 += 수(a[k][대출]) >= m1 and 수(a[k][이용]) >= m2
    print("멀쩡해 보이던 곳", 멀쩡, "정답의 %.3f" % (멀쩡 / 정답수))
    # 나은 쉬운 방법 - 무작위 : 시군구 묶음 다시 뽑기(곁들임, 고른 곳은 그대로)
    for 칸 in (대출, 이용, 예산):
        p = 짚기(시험, lambda k: (수(a[k][칸]), h(k)))
        g = defaultdict(lambda: [0, 0, 0, 0])
        for k in 시험:
            x = g[a[k]["_곳"]]; x[0] += k in p; x[1] += k in p and k in 멈춤; x[2] += 1; x[3] += k in 멈춤
        곳 = sorted(g); R = random.Random(105); d = []
        for _ in range(1000):
            t = [sum(z) for z in zip(*(g[R.choice(곳)] for _ in 곳))]
            d.append(t[1] / t[0] - t[3] / t[2])
        d.sort(); print("다시 뽑기", 칸, "적중률-전체 비율 2.5%%~97.5%%: %.4f ~ %.4f" % (d[25], d[974]))

main(sys.argv[1])
