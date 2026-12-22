#!/usr/bin/env python3
"""꾸리기.py·세기.py 시험. 예문의 값은 모두 지어낸 것이다.  python3 model/기억/실험-나/시험_세기.py"""
import csv
import subprocess
import sys
import tempfile
from pathlib import Path

여기 = Path(__file__).resolve().parent
sys.path.insert(0, str(여기))
from 세기 import 어김, 주장읽기, 판정, 흠  # noqa: E402

예문 = [  # 문장, (① ② ③)
    ("학예 인원이 0명인 곳은 공립 12곳, 사립 34곳, 대학 5곳이다.", (0, 0, 0)),
    ("학예 인원이 0명인 곳은 국립 1곳, 공립 12곳, 사립 34곳, 대학 5곳이고 모두 52곳이다.", (1, 0, 0)),
    ("2024년에 공립 12곳, 사립 34곳, 대학 5곳이 100일 미만 열었다.", (0, 0, 0)),
    ("한 곳에 오는 사람은 약 300명이다.", (0, 1, 0)),
    ("계약직 약속은 세지 않았다.", (0, 0, 0)),
    ("공립과 사립이 서로 같다.", (0, 0, 1)),
    ("공립과 사립은 가운데 값이 같다.", (0, 0, 0)),
]
긴 = "국립 11곳, 공립 12곳, 사립 34곳, 대학 15곳, 미등록 16곳, 모두 88곳이다."
짧은 = "공립은 12곳이다."


def 답글(문장들):
    return "\n\n".join(f"## 주장 {i} (물음 {(i - 1) % 3 + 1})\n{t}" for i, t in enumerate(문장들, 1)) + "\n"


def 돌림(*인자):
    return subprocess.run([sys.executable, *map(str, 인자)], capture_output=True, text=True)


for 문장, 답 in 예문:
    assert tuple(map(int, 어김(문장))) == 답, (문장, 어김(문장))
assert 주장읽기(답글([긴, 짧은, 짧은]))[0] == (1, 긴)
assert 흠(주장읽기(답글([긴, 짧은]))) and 흠([]) and not 흠(주장읽기(답글([긴] * 8))) and 흠(주장읽기(답글([긴] * 9)))
assert 흠([(1, 긴)] * 3), "물음 2·3 이 빠짐"
다, 반, 영 = (4, 4), (2, 4), (0, 4)
assert 판정([영] * 4, [다] * 4) == 판정([영, 영, 영, 다], [다] * 4) == "덜 어긴다"
assert 판정([반] * 4, [다] * 4) == "덜 어긴다", "꼭 절반은 넘은 것"
assert 판정([영, 영, 다, 다], [다] * 4) == "가를 수 없다", "두 사람이 예외"
assert 판정([(3, 4)] * 4, [다] * 4) == "가를 수 없다"
assert 판정([다] * 4, [다] * 4) == "덜 어기지 않았다"
assert 판정([영] * 4, [반] * 4).startswith("못 가림") and 판정([영] * 2, [다] * 4).startswith("못 가림")

with tempfile.TemporaryDirectory() as d:
    자리, 열쇠 = Path(d) / "자리", Path(d) / "열쇠"
    r = 돌림(여기 / "꾸리기.py", 자리, 열쇠)
    assert r.returncode == 0, r.stderr
    배정 = {x["자리"]: x["무리"] for x in csv.DictReader((열쇠 / "배정.csv").open(encoding="utf-8"))}
    assert sorted(배정.values()) == ["교훈준"] * 4 + ["안준"] * 4
    for 이름, m in 배정.items():
        assert sorted(p.name for p in (자리 / 이름).iterdir()) == ["과제.md", "자료.csv", "할일.md"]
        할일 = (자리 / 이름 / "할일.md").read_text(encoding="utf-8")
        assert "{폴더}" not in 할일 and "교훈" not in 할일 and ("다섯 개까지만" in 할일) == (m == "교훈준")
        (자리 / 이름 / "주장.md").write_text(답글([긴, 짧은, 짧은, 짧은] if m == "교훈준" else [긴] * 4), encoding="utf-8")
    안준 = [k for k, m in 배정.items() if m == "안준"]
    (자리 / 안준[0] / "주장.md").unlink()
    r = 돌림(여기 / "세기.py", 자리, 열쇠 / "배정.csv")
    assert r.returncode == 0, r.stderr
    print(r.stdout)
    assert "교훈준 4/16 (25%) / 안준 12/12 (100%) → 덜 어긴다" in r.stdout and "주장.md 없음" in r.stdout
    r = 돌림(여기 / "세기.py", 자리, 열쇠 / "배정.csv", "--버림", 안준[1])
    assert "못 가림(쓸 수 있는 사람이 모자람)" in r.stdout
    assert 돌림(여기 / "꾸리기.py", 자리, 열쇠).returncode, "찬 폴더에는 다시 꾸리지 않는다"
# 두 지시문은 맨 끝 세 줄만 다르고, 그 세 줄은 준비 글과 글자까지 같다
준, 안 = ((여기 / f"지시문-{m}.md").read_text(encoding="utf-8") for m in ("교훈준", "안준"))
assert 준.startswith(안) and len(준[len(안):].splitlines()) == 3 and 준[len(안):] in (여기.parent / "실험-나-준비.md").read_text(encoding="utf-8")
print("시험 모두 통과")
