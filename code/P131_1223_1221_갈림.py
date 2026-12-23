#!/usr/bin/env python3
"""P131 갈린 곳만 (model/시험/갈린-곳만/시험.md 그대로). 따로 푼 AI 셋의 답이 갈린 칸 안에 틀린 답이 몇 % 드나.
쓰기: python3 -I code/P131_1223_1221_갈림.py 강좌 <culture-files>
      python3 -I code/P131_1223_1221_갈림.py 유찰 <gov-lib-data> <답 폴더>
      python3 -I code/P131_1223_1221_갈림.py 도시"""
import csv, gzip, math, os, random, re, sys
여기 = os.path.dirname(os.path.abspath(__file__)); 뿌리 = os.path.dirname(여기)
def 표(p): return list(csv.DictReader(open(p, encoding="utf-8-sig")))
def 퍼(a, b): return f"{a}/{b}={100*a/b:.1f}%" if b else f"{a}/0"

def 셈(이름, 차례들, 정, k):
    """차례들: AI 셋의 칸 차례(앞일수록 짚음). 정: 칸→0/1. k: 짚는 수"""
    칸 = list(정); n = len(칸)
    짚 = [set(v[:k]) for v in 차례들]
    표수 = {c: sum(c in s for s in 짚) for c in 칸}
    갈 = {c for c in 칸 if 표수[c] in (1, 2)}
    틀 = [{c for c in 칸 if (c in s) != bool(정[c])} for s in 짚]
    문항 = set().union(*틀); 같 = 틀[0] & 틀[1] & 틀[2]
    모두 = sum(map(len, 틀)); 안 = sum(len(t & 갈) for t in 틀)
    볼, 잡 = len(갈) / n, 안 / 모두
    판 = "못 섬" if len(문항) < 15 else "깃발 값 있음" if 볼 <= .3 and 잡 >= .7 else "같이 틀림" if len(같) * 2 >= len(문항) else "못 가름"
    print(f"\n[{이름}] 칸 {n}, 정답이 '예' {sum(정.values())}, 짚는 수 {k}, 맞힌 수 {[sum(정[c] for c in s) for s in 짚]}")
    print(f"  볼 몫 {퍼(len(갈), n)} | 틀린 답 {[len(t) for t in 틀]} | 잡힌 몫 {퍼(안, 모두)}")
    print(f"  틀린 문항 {len(문항)}, 같이 틀림 {퍼(len(같), len(문항))} (헛짚음 {sum(not 정[c] for c in 같)}, 놓침 {sum(정[c] for c in 같)}) → {판}")
    print("  짚은 AI 수 → 칸·'예':", {j: (sum(표수[c] == j for c in 칸), sum(정[c] for c in 칸 if 표수[c] == j)) for j in range(4)})
    다 = {c for c in 칸 if (표수[c] >= 2) != bool(정[c])}
    print(f"  다수결 틀림 {len(다)}, 갈린 칸에 든 몫 {퍼(len(다 & 갈), len(다))}")
    헛 = [t & s for t, s in zip(틀, 짚)]; 놓 = [t - s for t, s in zip(틀, 짚)]
    for 말, v in (("헛짚음", 헛), ("놓침", 놓)):
        print(f"  {말} 답 가운데 갈린 칸 {퍼(sum(len(t & 갈) for t in v), sum(map(len, v)))}")
    # 하나만 있을 때: 자르는 금 가까운 칸을 같은 수만큼
    한, 셋 = [], []
    for v, t in zip(차례들, 틀):
        가까 = sorted(range(n), key=lambda i: (abs(i + .5 - k), i))[:len(갈)]
        한.append(len({v[i] for i in 가까} & t) / len(t)); 셋.append(len(t & 갈) / len(t))
    print("  셋이 필요한가: 금 가까운 칸 " + " ".join(f"{100*x:.1f}" for x in 한) + f" 평균 {100*sum(한)/3:.1f}% / 갈린 칸 " + " ".join(f"{100*x:.1f}" for x in 셋) + f" 평균 {100*sum(셋)/3:.1f}%")

def 강좌(자료):
    with gzip.open(f"{자료}/data/15061655/latest.csv.gz", "rt", encoding="utf-8-sig") as f:
        R = [r for r in csv.DictReader(f) if r["상태"] == "마감" and int(r["총인원"]) >= 1]
    빈 = lambda r: int(int(r["접수인원"]) < int(r["총인원"]) * .5)
    익 = [r for r in R if r["교육기간"][:10] <= "2017-12-31"]; 시 = [r for r in R if r["교육기간"][:10] > "2017-12-31"]
    random.Random(120).shuffle(시)  # P120_꾸러미.py 의 번호 매김
    정 = {str(i): 빈(r) for i, r in enumerate(시, 1)}
    답 = [[r["번호"].strip() for r in 표(f"{뿌리}/출품/시연/빈자리-강좌-미리-알림/답/그냥AI_{i}.csv")] for i in "123"]
    assert all(sorted(a) == sorted(정) for a in 답)
    셈("강좌·판정", 답, 정, len(시) // 5)
    b = sum(map(빈, 익)) / len(익); print("\n익히는 몫 바탕 비율", f"{b:.4f}")
    셈("강좌·바탕 비율만큼(참고)", 답, 정, round(b * len(시)))

def 유찰(자료, 폴더):
    길 = os.path.join(여기, "P111_문지기.py"); M = {"__name__": "빌림", "__file__": 길}
    exec(open(길, encoding="utf-8").read(), M)
    익, 시, _, _ = M["표본"](자료)
    시 = sorted(시, key=lambda r: M["h"]("섞기" + r["bidNtceNo"]))
    정 = {str(i): r["_유찰"] for i, r in enumerate(시, 1)}; 열 = {str(i): M["h"](r["bidNtceNo"]) for i, r in enumerate(시, 1)}
    print("시험 몫", len(시), "익히는 몫", len(익)); 답 = []
    for i in "123":
        p = {r["줄번호"].strip(): float(r["점수"]) for r in 표(f"{폴더}/나-{i}-답.csv")}
        if set(p) != set(정): sys.exit("줄번호가 시험 몫과 다르다(자료 판 확인)")
        답.append(sorted(p, key=lambda c: (-p[c], 열[c])))
    셈("유찰·판정", 답, 정, math.ceil(len(시) / 10))
    b = sum(r["_유찰"] for r in 익) / len(익); print("\n익히는 몫 바탕 비율", f"{b:.4f}")
    셈("유찰·바탕 비율만큼(참고)", 답, 정, round(b * len(시)))

def 도시():
    d = f"{뿌리}/model/시험/여러-도시-묻기"; 꼴 = {r["번호"]: r["답의 꼴"] for r in 표(d + "/꾸러미/문항.csv")}
    A = [{r["번호"]: r for r in 표(f"{d}/답/답_{x}.csv")} for x in "가나다"]
    assert all(set(a) == set(꼴) for a in A)
    def 답(r, q):
        값 = float(re.sub(r"[^\d.]", "", r["값"] or "") or "nan") if q != "이름" else None
        이 = frozenset(re.sub(r"^경기도\s*", "", x.strip()) for x in (r["이름"] or "").split(";") if x.strip()) if q != "수" else None
        return repr(값), 이
    근 = lambda r: frozenset(re.sub(r"[\sㆍ·‧]", "", x) for x in (r["근거"] or "").split(";") if x.strip())
    print("[도시] 물음", len(꼴), "갈림", [n for n, q in 꼴.items() if len({답(a[n], q) for a in A}) > 1],
          "| 근거 칸이 다른 물음", [n for n in 꼴 if len({근(a[n]) for a in A}) > 1])

if len(sys.argv) > 1 and sys.argv[1] in ("강좌", "유찰", "도시"): globals()[sys.argv[1]](*sys.argv[2:])
else: sys.exit(__doc__)
