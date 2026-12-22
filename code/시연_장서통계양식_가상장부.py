#!/usr/bin/env python3
"""가상 장부 240곳을 만든다. 모두 지어낸 도서관이다.
  python3 code/시연_장서통계양식_가상장부.py <나갈 폴더>
정의: 출품/시연/장서통계-양식/시험.md 3절. 난수 씨앗 20261223."""
import csv
import random
import sys
from pathlib import Path

씨앗 = 20261223
갈래들 = ["제적있음", "제적없음", "미입력", "이관만", "정정만", "제적과이관", "추정", "산출불가"]
칸 = ["번호", "갈래", "제적", "이관", "정정", "앞해도서", "늘어난도서", "올해도서"]


def 만들기(곳=30, 씨=씨앗):
    r = random.Random(씨)
    줄들 = []
    for 갈래 in 갈래들:
        for i in range(곳):
            권 = lambda: r.randint(50, 5000)
            제적 = 이관 = 정정 = 0
            참제적 = None                       # 장부에 안 적혔지만 실제로 나간 책
            if 갈래 in ("제적있음", "제적과이관", "추정"):
                제적 = 권()
            if 갈래 in ("이관만", "제적과이관"):
                이관 = 권()
            if 갈래 == "정정만":
                정정 = r.choice([-1, 1]) * r.randint(1, 3000)
            if 갈래 == "미입력":
                참제적, 제적, 이관, 정정 = (권() if i % 2 else 0), "", "", ""
            if 갈래 == "산출불가":
                참제적, 제적 = 권(), ""
            앞, 늘 = r.randint(20000, 150000), r.randint(500, 8000)
            나감 = 참제적 if 참제적 is not None else 제적
            올 = 앞 + 늘 - 나감 - (이관 or 0) + (정정 or 0)
            줄들.append([갈래, 제적, 이관, 정정, 앞, 늘, 올])
    r.shuffle(줄들)
    return [dict(zip(칸, [f"V{i:03d}", *줄])) for i, 줄 in enumerate(줄들, 1)]


if __name__ == "__main__":
    밖 = Path(sys.argv[1])
    밖.mkdir(parents=True, exist_ok=True)
    with open(밖 / "정답_장부.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, 칸)
        w.writeheader()
        w.writerows(만들기())
    print("240곳 저장:", 밖 / "정답_장부.csv")
