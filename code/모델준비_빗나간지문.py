#!/usr/bin/env python3
""""빗나간 지문" 후보를 코드로 고른다 (심화 2026-12-26 03:25 가 설계 — 단계는 lab/board/_모델준비/2026-12-26-0325-심화-감사와-빗나간지문.md).

  python3 code/모델준비_빗나간지문.py <gov-lib-data 경로>                       # 세기만 한다(쓰지 않음)
  python3 code/모델준비_빗나간지문.py <gov-lib-data 경로> --보기 5               # 후보 다섯을 화면에(공개 법규 글)
  python3 code/모델준비_빗나간지문.py <gov-lib-data 경로> --쓰기 모델준비/대기/검증/빗나간지문-1판-후보.jsonl [--몫 10]

무엇: 답이 있는 쌍(지문이 조항 하나)의 물음은 그대로 두고, 지문만 같은 법규의 "닮았지만 답이 없는 다른 조"로 바꾼 줄.
      답은 "근거 자료에 없음. 주어진 지문은 … 이고, 이 물음에 답할 내용은 이 지문에 없습니다." 한 틀.
왜:   지문 붙인 묶음에서 짧은 지문에는 거의 늘 답이 있다(모델준비_지문꼴검사.py 의 4번). 실제 쓰임에서는 찾아 준 조에 답이 없는 일이 흔하다.
고르는 법(기계): 근거가 한 법규의 조 하나 · 답에 수나 따옴표 이름이 있어 "없음"을 기계로 볼 수 있음 ·
      바꿀 조는 물음과 낱말(법규 이름에 든 낱말 빼고)이 셋 넘게 겹치는 다른 조 가운데 가장 닮은 것(목적·준용 조 제외, 앞뒤 두 조 안이면 먼저, 60~700자, 삭제 조·나라 법령의 시험 쪽 조·원래 조를 부르는 조·원래 조가 부르는 조 제외) ·
      원래 답의 수·이름이 그 조에 하나도 없음.
이 줄들은 `학습/` 에 넣지 않는다(같은 물음이 두 번 나오면 지문 없는 묶음에서는 서로 어긋난다). 검증 뒤 `학습-지문/빗나간지문-<판>.jsonl` 로만.
후보 파일은 `대기/검증/` 에 둔다(섞임검사가 `대기/` 의 다른 곳을 `학습/` 과 견주어 "같은 물음"으로 잡지 않게).
검증: 발췌 자리가 물음과 지문만 보고 "이 지문으로 답할 수 있는가"를 적는다. 답할 수 있다고 한 줄은 버린다.
"""
import csv
import glob
import json
import os
import re
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from 모델준비_지문검사 import 수들, 이름들, 눌림, _값  # noqa: E402
from 모델준비_지문붙이기 import 법규, 위치풀기, 뿌리말  # noqa: E402

뿌리 = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    인자 = [a for a in sys.argv[1:] if not a.startswith("--")]
    옵 = {sys.argv[i]: sys.argv[i + 1] for i in range(1, len(sys.argv) - 1) if sys.argv[i].startswith("--")}
    자료 = os.path.join(인자[0], "data")
    몫 = int(옵.get("--몫", 10))  # 짧은 답 있는 쌍 100에 몇 줄
    자치색인 = {}
    for r in csv.DictReader(open(os.path.join(자료, "ordinance", "index.csv"), encoding="utf-8-sig")):
        자치색인[r["자치법규일련번호"]] = os.path.join(자료, "ordinance", "text", r["경로"] + ".md")
    법색인 = {}
    for d, _, fs in os.walk(os.path.join(자료, "law")):
        for f in fs:
            m = re.match(r"\d+_(\d+)\.md$", f)
            if m:
                법색인[m.group(1)] = os.path.join(d, f)
    나눔 = json.load(open(os.path.join(뿌리, "모델준비", "나눔.json"), encoding="utf-8"))
    연것 = {}

    def 열기(주소):
        m = re.search(r"(ordinSeq|lsiSeq)=(\d+)", 주소)
        if not m:
            return None
        p = (자치색인 if m.group(1) == "ordinSeq" else 법색인).get(m.group(2))
        if not p or not os.path.exists(p):
            return None
        if p not in 연것:
            연것[p] = 법규(open(p, encoding="utf-8").read(), m.group(1) == "ordinSeq")
            if m.group(1) == "lsiSeq":
                일판 = set(나눔["법령_1판이_쓴_조"].get(os.path.basename(os.path.dirname(p)), []))
                연것[p].시험조 = {k for k in 연것[p].차례 if k[0] % 2 == 0 or k[0] in 일판}
        return 연것[p]

    조이름 = lambda k: f"제{k[0]}조" + (f"의{k[1]}" if k[1] else "")
    짧은, 후보 = 0, []
    까닭 = {}
    for f in sorted(glob.glob(os.path.join(뿌리, "모델준비", "학습-지문", "*.jsonl"))):
        if os.path.basename(f).startswith("빗나간지문"):
            continue
        for 줄 in open(f, encoding="utf-8"):
            o = json.loads(줄)
            if o["답"].startswith("근거 자료에 없음") or o.get("지문범위") != "조항" or len(o["지문"]) >= 800:
                continue
            짧은 += 1

            def 빼(왜):
                까닭[왜] = 까닭.get(왜, 0) + 1

            if o["갈래"] not in ("법령", "조례", "실무"):
                빼("갈래가 계산·통계"); continue
            주소들 = {g.get("주소", "") for g in o["근거"]}
            if len(주소들) != 1:
                빼("근거 법규가 둘 이상"); continue
            법 = 열기(next(iter(주소들)))
            if 법 is None:
                빼("원문 못 엶"); continue
            조들 = set()
            for g in o["근거"]:
                a, b, 전체 = 위치풀기(g.get("위치", ""))
                조들 |= {(x[0], x[1]) for x in a}
                if b or 전체:
                    조들.add(None)
            if None in 조들 or not 조들 or not all(k in 법.조 for k in 조들):
                빼("근거가 별표·전체이거나 조를 못 찾음"); continue
            답수 = {_값(x) for x in 수들(o["답"])} - {_값(x) for x in 수들(o["질문"])}
            답이름 = [n for n in 이름들(o["답"]) if len(눌림(n)) >= 3]
            if not 답수 and not 답이름:
                빼("답에 수·이름이 없어 기계로 못 봄"); continue
            원글 = "\n".join(법.조글(k) for k in 조들)
            q = 뿌리말(o["질문"])
            고름 = None
            g이름 = o["근거"][0]["출처"].split("(")[0]  # 법규 이름에 든 낱말(시군구·도서관 이름)은 겹침으로 치지 않는다
            for k in 법.차례:
                if k in 조들 or k in 법.시험조:
                    continue
                글 = 법.조글(k)
                if not 60 <= len(글) <= 700 or re.search(r"^제\d+조(의\d+)?\s*\(?\s*삭\s*제", 글):
                    continue
                if any(re.search(조이름(c) + r"(?!의?\d)", 글) for c in 조들) or re.search(조이름(k) + r"(?!의?\d)", 원글):
                    continue
                if {_값(x) for x in 수들(re.sub(r"^제\d+조(의\d+)?", "", 글))} & 답수 or any(눌림(n) in 눌림(글) for n in 답이름):
                    continue
                if re.match(r"제\d+조(의\d+)?\s?\((목적|준용|시행규칙|규칙|위임|다른 법[률령]과의 관계|권한의 위임[^)]*)\)", 글):
                    continue  # 목적·준용 조는 너무 쉬운 빗나감이다
                겹 = q & 뿌리말(re.sub(r"^.*\n?", "", 글, count=1) if "\n" in 글 else 글) - 뿌리말(g이름)
                if len(겹) < 3:
                    continue
                점 = len(겹) / (len(뿌리말(글)) ** 0.5 + 3)
                if 점 > 0 and min(abs(k[0] - c[0]) for c in 조들) <= 2:
                    점 += 0.3  # 가까운 조(검색이 옆 조를 가져오는 꼴)를 먼저
                if 고름 is None or 점 > 고름[0]:
                    고름 = (점, k, 글)
            if 고름 is None or 고름[0] <= 0:
                빼("닮은 다른 조가 없음"); continue
            g0 = o["근거"][0]
            머리 = re.match(r"제\d+조(?:의\d+)?\s?\([^)]*\)", 고름[2])
            후보.append({
                "id": "빗나감-" + o["id"], "질문": o["질문"],
                "답": f"근거 자료에 없음. 주어진 지문은 {g0['출처'].split('(')[0].strip()} {머리.group(0) if 머리 else 조이름(고름[1])}이고, 이 물음에 답할 내용은 이 지문에 없습니다.",
                "근거": [{"출처": g0["출처"], "위치": 조이름(고름[1]), "주소": g0["주소"]}], "갈래": o["갈래"], "이용조건": o["이용조건"],
                "만든이": "코드(모델준비_빗나간지문.py)", "검증": "미검증", "짝": o["id"],
                "지문": f"[{g0['출처']}]\n{고름[2]}", "지문범위": "빗나간조"})
    # id 로 정해 고른다(돌릴 때마다 같게). 갈래마다 같은 몫
    고른 = [c for c in 후보 if zlib.crc32(c["id"].encode()) % 100 < 100 * 몫 * 짧은 / max(1, len(후보)) / 100]
    갈 = {}
    for c in 고른:
        갈[c["갈래"]] = 갈.get(c["갈래"], 0) + 1
    print(f"짧은 지문에 답 있는 쌍 {짧은} · 기계로 고를 수 있는 후보 {len(후보)} · 이번에 고른 것 {len(고른)} (갈래 {갈})")
    print("후보에서 빠진 까닭", 까닭)
    if "--보기" in 옵:
        for c in 고른[: int(옵["--보기"])]:
            print("\n#", c["id"], "\nQ:", c["질문"], "\nA:", c["답"], "\n" + c["지문"])
    if "--쓰기" in 옵:
        with open(옵["--쓰기"], "w", encoding="utf-8") as w:
            for c in 고른:
                w.write(json.dumps(c, ensure_ascii=False) + "\n")
        print("씀:", 옵["--쓰기"], len(고른))


if __name__ == "__main__":
    main()
