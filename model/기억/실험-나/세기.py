#!/usr/bin/env python3
"""실험 나 세기: 자리마다 주장.md 에서 어긴 문장을 세고 통과선.md 의 선으로 가른다.

  python3 model/기억/실험-나/세기.py <자리 폴더> <열쇠 폴더>/배정.csv [--버림 자리3,자리5]
  python3 model/기억/실험-나/세기.py --우연      # 두 무리가 똑같을 때 우연히 "덜 어긴다"가 나올 확률

세는 규칙은 code/교훈세기.py 의 것을 그대로 불러 쓴다(교훈 대장의 "넣기 전 값"과 같은 자).
--버림 은 통과선.md 4절의 까닭이 있을 때만 쓰고, 까닭을 진행 글에 적는다. 파일이 없거나 꼴이 틀린 자리는 스스로 버린다.
"""
import argparse
import csv
import random
import re
import sys
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "code"))
from 교훈세기 import 값들, 백틱, 어김  # noqa: E402

교훈 = ["① 값 5개 넘음", "② 어림말", "③ 뜻이 갈리는 같다"]
최소사람, 바탕선 = 3, 2 / 3


def 주장읽기(글):
    """'## 주장 N (물음 M)' 다음부터 다음 제목 앞까지가 주장 하나. [(물음, 문장)]"""
    조각 = re.split(r"(?m)^##[ \t]*주장[ \t]*\d+[ \t]*\(물음[ \t]*(\d+)\)[ \t]*$", 글)
    return [(int(조각[i]), 조각[i + 1].strip()) for i in range(1, len(조각), 2)]


def 흠(주장):
    if not 3 <= len(주장) <= 8:
        return f"주장 {len(주장)}개(3~8개가 아님, 또는 제목 꼴이 다름)"
    if {q for q, _ in 주장} != {1, 2, 3}:
        return "답하지 않은 물음이 있거나 없는 물음 번호"
    if any(not t for _, t in 주장):
        return "빈 주장"
    if any(re.search(r"(?m)^#", t) for _, t in 주장):
        return "꼴이 다른 제목이 섞임"
    return None


def 판정(준, 안준):
    """사람마다 (어긴 수, 주장 수). ①에만 쓴다."""
    if min(len(준), len(안준)) < 최소사람:
        return "못 가림(쓸 수 있는 사람이 모자람)"
    몫 = [sum(a for a, _ in g) / sum(n for _, n in g) for g in (준, 안준)]
    if 몫[1] < 바탕선:
        return "못 가림(안 준 무리도 별로 어기지 않음)"
    가운데 = median(a / n for a, n in 안준)
    낮은이 = sum(a / n < 가운데 for a, n in 준)
    if 몫[0] <= 몫[1] / 2 and 낮은이 >= len(준) - 1:
        return "덜 어긴다"
    if 몫[0] >= 몫[1]:
        return "덜 어기지 않았다"
    return "가를 수 없다"


def 우연():
    """사람마다 버릇이 다르다고 치고(베타 분포, 사람 안 상관 0.3) 두 무리의 참 몫이 같을 때. 주장은 4개씩."""
    r = random.Random(20261223)
    print("무리당 사람\t참 몫\t우연히 '덜 어긴다'")
    for n in (3, 4):
        for p in (.95, .8, .67, .5):
            a, b, 번 = p * .7 / .3, (1 - p) * .7 / .3, 20000
            def 무리():
                return [(sum(r.random() < q for _ in range(4)), 4) for q in (r.betavariate(a, b) for _ in range(n))]
            print(f"{n}\t{p:.0%}\t{sum(판정(무리(), 무리()) == '덜 어긴다' for _ in range(번)) / 번:.1%}")


def main():
    a = argparse.ArgumentParser()
    a.add_argument("자리", type=Path, nargs="?")
    a.add_argument("배정", type=Path, nargs="?")
    a.add_argument("--버림", default="")
    a.add_argument("--우연", action="store_true")
    x = a.parse_args()
    if x.우연:
        return 우연()
    if not (x.자리 and x.배정):
        a.error("자리 폴더와 배정.csv 를 준다")
    배정 = {r["자리"]: r["무리"] for r in csv.DictReader(x.배정.open(encoding="utf-8"))}
    버림 = set(filter(None, x.버림.split(",")))
    if 버림 - set(배정):
        sys.exit(f"없는 자리: {sorted(버림 - set(배정))}")
    무리 = {"교훈준": [], "안준": []}
    print("자리\t무리\t주장\t① \t② \t③ \t값 합\t백틱 안 숫자")
    for 이름, m in 배정.items():
        p = x.자리 / 이름 / "주장.md"
        주장 = 주장읽기(p.read_text(encoding="utf-8")) if p.is_file() else []
        까닭 = "손으로 버림" if 이름 in 버림 else "주장.md 없음" if not p.is_file() else 흠(주장)
        if 까닭:
            print(f"{이름}\t{m}\t버림: {까닭}")
            continue
        어긴 = [어김(t) for _, t in 주장]
        셈 = [sum(e[i] for e in 어긴) for i in range(3)]
        값합 = sum(len(값들(re.sub(백틱, " ", t))) for _, t in 주장)
        숨은 = sum(len(re.findall(r"\d+", b)) for _, t in 주장 for b in re.findall(백틱, t))
        무리[m].append((셈, len(주장), 값합))
        print(f"{이름}\t{m}\t{len(주장)}\t" + "\t".join(map(str, 셈)) + f"\t{값합}\t{숨은}")
    print()
    for i, 말 in enumerate(교훈):
        칸 = []
        for m, g in 무리.items():
            n = sum(k for _, k, _ in g)
            칸.append(f"{m} {sum(s[i] for s, _, _ in g)}/{n}" + (f" ({sum(s[i] for s, _, _ in g) / n:.0%})" if n else ""))
        끝 = 판정(*[[(s[0], k) for s, k, _ in 무리[m]] for m in ("교훈준", "안준")]) if i == 0 else "적기만 함(이 크기로는 가르지 않음)"
        print(f"{말}: {' / '.join(칸)} → {끝}")
    if all(무리.values()):
        가운데 = {m: median(v for *_, v in g) for m, g in 무리.items()}
        print(f"한 사람이 실은 값의 합, 가운데 값: 교훈준 {가운데['교훈준']} / 안준 {가운데['안준']}")
        if 가운데["교훈준"] < 가운데["안준"] / 2:
            print("붙일 말: 값을 나눠 실은 것이 아니라 절반 넘게 덜 실었다(통과선 3절)")


if __name__ == "__main__":
    main()
