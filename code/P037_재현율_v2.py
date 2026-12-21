#!/usr/bin/env python3
"""P037 둘째 바퀴 — 묶음별 판정 수, 재검증 일치율, 정의 부족 유형의 변화.

규칙: lab/board/P037/세는-규칙-v1.md + 세는-규칙-v1.1.md (두 판 값을 다 낸다)
표(손으로 만듦): lab/board/P037/gpt판정_표_v2_1222_05.csv
  python3 code/P037_재현율_v2.py        # 저장소 뿌리에서
검사: 근거줄이 글에 그대로 있나, 주장 id 가 글·claims 에 있나, 빠진 gpt 글이 없나, 글에 나온 주장 id 중 표에 없는 것,
      12-21 줄이 첫 바퀴 표와 같은가.
"""
import csv
import glob
import importlib
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
옛 = importlib.import_module("P037_재현율")
표길 = "lab/board/P037/gpt판정_표_v2_1222_05.csv"
갈래 = 옛.셈갈래


def main():
    R = list(csv.DictReader(open(표길, encoding="utf-8")))
    주장 = 옛.주장_목록(Path("."))
    문제 = []
    글들 = {}
    for r in R:
        글 = 글들.setdefault(r["gpt글"], Path(r["gpt글"]).read_text(encoding="utf-8"))
        if r["근거줄"] not in 글 or not r["근거줄"]:
            문제.append((r["번호"], r["주장id"], "근거줄 없음"))
        # P036 0102 는 "C036-02~07" 처럼 범위로도 쓰지만 줄마다 id 가 따로 있다
        if r["판정갈래"] in 갈래 + ["반론만"] and not 옛.글에_id(글, r["주장id"]):
            문제.append((r["번호"], r["주장id"], "id 가 글에 없음"))
        if r["판정갈래"] != "주장밖" and r["주장id"] not in 주장:
            문제.append((r["번호"], r["주장id"], "claims 에 없음"))
        for k in ("판정갈래", "판정갈래_v11"):
            if r[k] not in 갈래 + 옛.뺌갈래:
                문제.append((r["번호"], k, r[k]))
    옛표 = list(csv.DictReader(open("lab/board/P037/gpt판정_표.csv", encoding="utf-8")))
    같은 = all(a["주장id"] == b["주장id"] and a["판정갈래"] == b["판정갈래"] and a["정의부족유형"] == b["정의부족유형"] and a["근거줄"] == b["근거줄"] for a, b in zip(옛표, R))
    print("검사:", "통과" if not 문제 else 문제, "| 첫 바퀴 36줄과 같음:", 같은)
    print("표에 없는 gpt 글:", sorted(set(glob.glob("lab/board/P*/*-gpt.md")) - set(글들)))
    for g, 글 in sorted(글들.items()):
        if "/2026-12-22-" in g:
            안 = set(re.findall(r"C\d{3}-\d{2}", 글)) - {r["주장id"] for r in R if r["gpt글"] == g}
            if 안:
                print("  글에 나오나 표에 없는 id(전제·언급):", g.split("board/")[1], sorted(안))

    for 판 in ("판정갈래", "판정갈래_v11"):
        유 = "정의부족유형" if 판 == "판정갈래" else "정의부족유형_v11"
        S = [r for r in R if r[판] in 갈래]
        print(f"\n===== {'v1' if 판 == '판정갈래' else 'v1.1'} =====")

        def 줄(이름, rs):
            c = Counter(r[판] for r in rs); n = len(rs)
            print(f"{이름}: {n} — " + " · ".join(f"{g} {c[g]}" for g in 갈래) + f" | 같음 {c['같음'] / n:.1%}")
        for m in ("12-21", "12-22 01:02", "12-22 05:05"):
            줄(f"[{m}] 쌍", [r for r in S if r["묶음"] == m])
        판들 = defaultdict(list)
        for r in S:
            판들[r["주장id"]].append(r)
        for v in 판들.values():
            v.sort(key=lambda r: (r["들어온시각"], r["gpt글"]))
        첫 = [v[0] for v in 판들.values()]; 끝 = [v[-1] for v in 판들.values()]
        줄("전체 쌍", S); 줄("전체 주장 첫 판정", 첫); 줄("전체 주장 마지막 판정", 끝)
        줄("  P037 빼고 첫 판정", [r for r in 첫 if not r["주장id"].startswith("C037")])
        줄("  원천 공개만 첫 판정", [r for r in 첫 if r["원천구분"] == "공개"])
        for m in ("12-21", "12-22 01:02", "12-22 05:05"):
            줄(f"  이 묶음에서 처음 본 주장 [{m}]", [r for r in 첫 if r["묶음"] == m])

        print("재검증(다름·정의 부족을 받은 주장마다, 고친 판의 다음 묶음 첫 판정)")
        본 = set(); 결과 = defaultdict(list)
        for r in S:
            if r["판정갈래"] not in ("다름", "확인못함-정의") or (r["주장id"], r["묶음"]) in 본:
                continue
            본.add((r["주장id"], r["묶음"]))
            뒤 = [x for x in S if r["재검증id"] and x["주장id"] == r["재검증id"] and x["묶음"] > r["묶음"]]
            뒤.sort(key=lambda x: x["들어온시각"])
            첫갈 = "12-21 정의 부족" if r["묶음"] == "12-21" and r["판정갈래"] == "확인못함-정의" and r["주장id"] != "C028-02" else \
                  "12-21 다름" if r["묶음"] == "12-21" else r["묶음"]
            결과[첫갈].append((r["주장id"], r["재검증id"], 뒤[0][판] if 뒤 else "없음"))
        합 = Counter()
        for g, xs in 결과.items():
            c = Counter(x[2] for x in xs); n = len(xs) - c["없음"]
            합.update({"같음": c["같음"], "본": n, "없음": c["없음"]})
            print(f"  {g}: 받은 {len(xs)}, 다시 본 {n}, 같음 {c['같음']}", [f"{a}→{b}:{v}" if a != b else f"{a}:{v}" for a, b, v in xs if v != "없음"])
        print(f"  합: 다시 본 {합['본']}, 같음 {합['같음']}")

        print("정의 부족 유형(쌍, 다름+정의)")
        for m in ("12-21", "12-22 01:02", "12-22 05:05"):
            rs = {(r["주장id"]): r[유] for r in reversed(S) if r["묶음"] == m and r[판] in ("다름", "확인못함-정의")}
            print(f"  [{m}] 주장 {len(rs)}", dict(sorted(Counter(rs.values()).items())))
        d = {}
        for r in S:
            if r[판] == "다름":
                d.setdefault(r["묶음"], []).append(f"{r['주장id']}({r['다름세부']},{r['다름뒤']})")
        print("다름:", d)
    print("\n분모 밖:", dict(Counter((r["묶음"], r["판정갈래"]) for r in R if r["판정갈래"] in 옛.뺌갈래)))
    return 1 if 문제 else 0


if __name__ == "__main__":
    sys.exit(main())
