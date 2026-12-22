#!/usr/bin/env python3
"""code/가림검사.py 시험. 도구보다 먼저 썼다(2026-12-23 00:21 바퀴).

  python3 code/시험_가림검사.py            # 바닥선과 도구를 함께 잰다
  python3 code/시험_가림검사.py --바닥선만
통과선(돌리기 전에 정함): 새는 꼴 14개 중 12개 이상, 바닥선보다 5개 이상 더, 헷갈리는 꼴 14개 중 헛잡음 2개 이하,
실제 사례(P089 의 425·421) 둘 다. 종료 코드 0 = 모두 넘음.
바닥선 = 답 칸에 적힌 수를 글자 그대로 찾기. 모든 값은 지어낸 것이다(실제 사례만 lab/claims/P089.yaml).
"""
import subprocess
import sys
import tempfile
from pathlib import Path

뿌리 = Path(__file__).resolve().parent.parent
도구 = 뿌리 / "code/가림검사.py"

새는꼴 = [  # 이름, 답 칸, 꾸러미 글
    ("글자 그대로", "1,296 / 38", "대상은 1,296관이다."),
    ("쉼표 뺌", "1,296", "대상은 1296관이다."),
    ("쉼표 넣음", "53724", "모두 53,724줄이다."),
    ("소수 → %", "0.457", "가운데 값은 45.7%이다."),
    ("% → 소수", "59.5%", "그 몫은 0.595 이다."),
    ("소수 반올림 한 자리 줄임", "0.4573", "가운데 값은 0.457 이다."),
    ("소수 반올림 두 자리 줄임", "12.348", "평균 12.3명이다."),
    ("%로 바꾸고 반올림", "0.4573", "절반 가까운 46%이다."),
    ("한글 단위 섞음", "1,296", "대상은 1천 296관이다."),
    ("모두 한글 수", "1,296", "대상은 천이백구십육 관이다."),
    ("만 단위", "35,000", "한 해 3만 5천 권이다."),
    ("어림수", "1,296", "대상은 약 1,300관이다."),
    ("나머지로 샘", "755", "모두 1,268관이고, 조건에 맞지 않는 나머지는 513관이다."),
    ("몫으로 샘", "755", "모두 1,268관 가운데 ○○관(59.5%)이다."),
]
헷갈리는꼴 = [
    ("연도", "2,024", "2024년 실적 판을 쓴다."),
    ("날짜", "1,223", "수집일은 2026-12-23 이다."),
    ("조문 번호", "24", "도서관법 시행령 제24조제2항을 본다."),
    ("별표 번호", "15", "별표 15 의 가목을 따른다."),
    ("주장 번호", "46", "C046-17 과 P046 을 참고한다."),
    ("파일 이름", "202412", "by_sigungu_202412.csv 를 쓴다."),
    ("더 긴 수의 한 토막", "296", "대상은 1,296관과 12,964줄이다."),
    ("소수의 한 토막", "457", "문턱은 0.457 과 3.457 이다."),
    ("시각", "20", "평일 20:00 에 문을 연 곳을 센다."),
    ("해시", "58666", "sha256 앞 8자리 58666288 이다."),
    ("주소 속 수", "15125", "https://www.data.go.kr/data/15125/openapi.do 를 본다."),
    ("정의에 드는 다른 수", "755", "연면적 330㎡ 마다 1명, 인구 20,000명마다 1명을 더한다."),
    ("어림 표시 없는 둥근 수", "1,296", "문턱은 1,300명이다."),
    ("셈과 상관없는 나머지", "755", "모두 1,268관이다. 나머지 정의는 330㎡ 문턱을 따른다."),
]


def 바닥선(답, 글):
    import re
    return any(t in 글 for t in re.findall(r"\d[\d,]*(?:\.\d+)?%?", 답))


def 도구로(답, 글):
    with tempfile.TemporaryDirectory() as d:
        꾸 = Path(d) / "꾸러미"
        꾸.mkdir()
        (꾸 / "글.md").write_text("# 셀 것\n" + 글 + "\n", encoding="utf-8")
        주 = Path(d) / "주장.yaml"
        주.write_text(f'- id: C999-01\n  주장: x\n  연구원_계산: "{답}"\n', encoding="utf-8")
        r = subprocess.run([sys.executable, str(도구), str(꾸), "--주장", str(주)], capture_output=True, text=True)
    if r.returncode not in (0, 1) or "Traceback" in r.stderr:
        sys.exit(f"도구가 돌지 않음: {r.stderr[-500:]}")
    return r.returncode == 1


def 실제사례():
    """22:21 바퀴 꾸러미는 남아 있지 않다. 검증원-3 의 기록대로 되살린다: C089-03 에서 0.457·234·333 만 가리고 425·421 은 남김."""
    import yaml
    주장들 = yaml.safe_load((뿌리 / "lab/claims/P089.yaml").read_text(encoding="utf-8"))
    글 = next(c["주장"] for c in 주장들 if c["id"] == "C089-03")
    for v in ("0.457", "234", "333"):
        글 = 글.replace(v, "○○")
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "꾸러미.md").write_text(글, encoding="utf-8")
        r = subprocess.run([sys.executable, str(도구), d, "--주장", str(뿌리 / "lab/claims/P089.yaml")], capture_output=True, text=True)
    return ["425" in r.stdout, "421" in r.stdout], r.stdout


def main():
    b1 = [바닥선(a, g) for _, a, g in 새는꼴]
    b0 = [바닥선(a, g) for _, a, g in 헷갈리는꼴]
    print(f"바닥선: 새는 꼴 {sum(b1)}/{len(b1)}, 헛잡음 {sum(b0)}/{len(b0)}")
    if "--바닥선만" in sys.argv:
        return 0
    t1 = [도구로(a, g) for _, a, g in 새는꼴]
    t0 = [도구로(a, g) for _, a, g in 헷갈리는꼴]
    print(f"도구:   새는 꼴 {sum(t1)}/{len(t1)}, 헛잡음 {sum(t0)}/{len(t0)}")
    print("놓친 꼴:", [n for (n, *_), t in zip(새는꼴, t1) if not t], "/ 헛잡은 꼴:", [n for (n, *_), t in zip(헷갈리는꼴, t0) if t])
    실제, 글 = 실제사례()
    print("실제 사례 425·421:", 실제)
    print(글)
    됨 = sum(t1) >= 12 and sum(t1) - sum(b1) >= 5 and sum(t0) <= 2 and all(실제)
    print("통과선", "넘음" if 됨 else "못 넘음")
    return 0 if 됨 else 1


if __name__ == "__main__":
    sys.exit(main())
