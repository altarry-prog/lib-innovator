#!/usr/bin/env python3
"""P037 — 우리 주장은 바깥(gpt 아스트라)에서 다시 만들어지나.

세는 규칙: lab/board/P037/세는-규칙-v1.md
판정 표(손으로 만듦): lab/board/P037/gpt판정_표.csv

  python3 code/P037_재현율.py            # 저장소 뿌리에서 실행
  python3 code/P037_재현율.py --표 <csv> # 다른 판정 표로

하는 일
 1. 검사: 표의 근거줄이 그 gpt 글에 그대로 있는지, 셈에 드는 줄의 주장 id 가 글에 있는지
    ("C010-08·09" 처럼 줄여 쓴 것도 인정), 주장 id 가 lab/claims 에 있는지.
 2. 셈: 분모(서로 다른 주장), 첫 판정·마지막 판정 갈래별 수(전체 / 원천 공개만),
    다름 세부·다름 뒤, 정의 부족 유형, 문제별, 고친 뒤 결론, 고친 뒤 gpt 재검증.
"""
import argparse
import csv
import glob
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import yaml

셈갈래 = ["같음", "다름", "확인못함-정의", "확인못함-접근", "확인못함-계산"]
뺌갈래 = ["gpt먼저", "반론만", "주장밖"]


def 주장_목록(뿌리):
    모두 = {}
    for f in sorted(glob.glob(str(뿌리 / "lab/claims/*.yaml"))):
        for c in yaml.safe_load(open(f, encoding="utf-8")) or []:
            모두[c["id"]] = c
    return 모두


def 글에_id(글, cid):
    if cid in 글:
        return True
    m = re.match(r"(C\d{3}-)(\d{2})$", cid)
    if not m:
        return False
    # "C010-08·09" 처럼 앞 주장 뒤에 번호만 붙인 꼴
    return re.search(re.escape(m.group(1)) + r"\d{2}(·\d{2})*·" + m.group(2), 글) is not None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--표", default="lab/board/P037/gpt판정_표.csv")
    ap.add_argument("--뿌리", default=".")
    a = ap.parse_args()
    뿌리 = Path(a.뿌리)
    줄들 = list(csv.DictReader(open(뿌리 / a.표, encoding="utf-8")))
    주장 = 주장_목록(뿌리)

    # 1. 검사
    문제 = []
    for r in 줄들:
        p = 뿌리 / r["gpt글"]
        if not p.exists():
            문제.append(f"{r['번호']}: 글 없음 {r['gpt글']}")
            continue
        글 = p.read_text(encoding="utf-8")
        if r["근거줄"] not in 글:
            문제.append(f"{r['번호']}: 근거줄이 글에 없음")
        if r["판정갈래"] not in 셈갈래 + 뺌갈래:
            문제.append(f"{r['번호']}: 모르는 갈래 {r['판정갈래']}")
        if r["판정갈래"] in 셈갈래 + ["반론만"] and not 글에_id(글, r["주장id"]):
            문제.append(f"{r['번호']}: 주장 id {r['주장id']} 가 글에 없음")
        if r["판정갈래"] != "주장밖" and r["주장id"] not in 주장:
            문제.append(f"{r['번호']}: claims 에 없는 id {r['주장id']}")
    print("== 검사:", "통과" if not 문제 else f"{len(문제)}건")
    for m in 문제:
        print("  ", m)

    # 2. 셈
    셈 = [r for r in 줄들 if r["판정갈래"] in 셈갈래]
    뺌 = [r for r in 줄들 if r["판정갈래"] in 뺌갈래]
    gpt글 = sorted({r["gpt글"] for r in 셈})
    print(f"\n== 쌍(판정 횟수): 셈 {len(셈)} · 분모 밖 {len(뺌)} {dict(Counter(r['판정갈래'] for r in 뺌))}")
    print(f"   판정이 든 gpt 글 {len(gpt글)}개, 들어온 묶음 {sorted({r['들어온시각'] for r in 셈})}")

    판 = defaultdict(list)
    for r in 셈:
        판[r["주장id"]].append(r)
    for v in 판.values():
        v.sort(key=lambda r: (r["들어온시각"], r["gpt글"]))
    첫 = {k: v[0] for k, v in 판.items()}
    끝 = {k: v[-1] for k, v in 판.items()}
    여러번 = {k: [x["판정갈래"] for x in v] for k, v in 판.items() if len(v) > 1}

    def 표시(이름, 모음, 공개만=False):
        고른 = {k: r for k, r in 모음.items() if (not 공개만 or r["원천구분"] == "공개")}
        c = Counter(r["판정갈래"] for r in 고른.values())
        n = len(고른)
        칸 = " · ".join(f"{g} {c.get(g, 0)}" for g in 셈갈래)
        print(f"   {이름}{' (원천 공개만)' if 공개만 else ''}: 주장 {n}개 — {칸}  (같음 {c.get('같음', 0)}/{n})")

    print("\n== 첫 판정 / 마지막 판정")
    표시("첫 판정", 첫)
    표시("첫 판정", 첫, True)
    표시("마지막 판정", 끝)
    표시("마지막 판정", 끝, True)
    print("   여러 번 판정된 주장:", 여러번)
    print("   원천 섞임(비공개 포함):", sorted(k for k, r in 첫.items() if r["원천구분"] != "공개"))

    print("\n== 같음 중 부분만 계산 / 반론 붙음")
    같 = [r for r in 첫.values() if r["판정갈래"] == "같음"]
    print("   부분:", sorted(r["주장id"] for r in 같 if r["범위"] == "부분"),
          " 반론 붙음:", sorted(r["주장id"] for r in 같 if r["반론붙음"] == "예"))

    print("\n== 다름(첫·마지막 어느 쪽이든 한 번이라도)")
    다름 = {r["주장id"]: r for r in 셈 if r["판정갈래"] == "다름"}
    print("   세부:", dict(Counter(r["다름세부"] for r in 다름.values())),
          " 뒤:", dict(Counter(r["다름뒤"] for r in 다름.values())), sorted(다름))

    print("\n== 정의 부족 유형 (주장마다 다름·확인못함-정의 중 첫 것)")
    유형 = {}
    for k, v in 판.items():
        for r in v:
            if r["정의부족유형"]:
                유형.setdefault(k, r["정의부족유형"])
    c = Counter(유형.values())
    for t in sorted(c):
        print(f"   {t}: {c[t]} {sorted(k for k, x in 유형.items() if x == t)}")

    print("\n== 고친 뒤 (다름·확인못함-정의 주장, 마지막 줄 기준)")
    고침 = {}
    for k, v in 판.items():
        for r in v:
            if r["고친뒤"]:
                고침[k] = r
    c = Counter(r["고친뒤"] for r in 고침.values())
    print("   ", dict(c), "  주장", len(고침))
    for g in ["남음", "바뀜", "고치지않음"]:
        print(f"   {g}: {sorted(k for k, r in 고침.items() if r['고친뒤'] == g)}")
    재 = Counter(r["고친뒤_gpt재검증"] for r in 고침.values() if r["고친뒤"] != "고치지않음")
    print("   고친 판에 대한 gpt 재검증:", dict(재))

    print("\n== 문제별 (첫 판정)")
    문제별 = defaultdict(Counter)
    for k, r in 첫.items():
        문제별["P" + k[1:4]][r["판정갈래"]] += 1
    for p in sorted(문제별):
        c = 문제별[p]
        print(f"   {p}: 주장 {sum(c.values())} — " + " · ".join(f"{g} {c[g]}" for g in 셈갈래 if c[g]))

    print("\n== 지금 claims 상태 (첫 판정 갈래별)")
    for g in 셈갈래:
        ks = sorted(k for k, r in 첫.items() if r["판정갈래"] == g)
        if ks:
            print(f"   {g}: " + ", ".join(f"{k}={주장.get(k, {}).get('상태', '?')}" for k in ks))
    print("   gpt먼저 주장 상태:", ", ".join(f"{r['주장id']}={주장.get(r['주장id'], {}).get('상태', '?')}"
                                       for r in 뺌 if r["판정갈래"] == "gpt먼저"))
    return 1 if 문제 else 0


if __name__ == "__main__":
    sys.exit(main())
