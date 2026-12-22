"""근거 장부(lab/claims/*.yaml)의 주장을 id 하나씩 세어 상태별 수를 낸다.

쓰는 법: python3 code/장부_세기.py [--목록 미검증]   (--목록 은 그 상태인 id 를 보여 준다)
모르는 상태나 겹친 id 가 있으면 알리고 1 로 끝난다.
"""
import sys
from collections import Counter
from pathlib import Path

import yaml

상태들 = ["확인", "불일치", "미검증", "대체됨", "철회"]
장부 = Path(__file__).resolve().parent.parent / "lab" / "claims"

줄 = [(x["id"], str(x.get("상태", "")).strip(), f.name)
     for f in sorted(장부.glob("*.yaml")) for x in (yaml.safe_load(f.read_text(encoding="utf-8")) or [])]
수 = Counter(상태 for _, 상태, _ in 줄)
print(" · ".join(f"{s} {수[s]}" for s in 상태들) + f" · 합 {len(줄)}")

if "--목록" in sys.argv[1:-1]:
    고름 = sys.argv[sys.argv.index("--목록") + 1]
    print(", ".join(i for i, 상태, _ in 줄 if 상태 == 고름))

겹침 = [i for i, n in Counter(i for i, _, _ in 줄).items() if n > 1]
모름 = [(i, 상태, f) for i, 상태, f in 줄 if 상태 not in 상태들]
if 겹침 or 모름:
    sys.exit(f"살펴볼 것 — 겹친 id: {겹침} / 모르는 상태: {모름}")
