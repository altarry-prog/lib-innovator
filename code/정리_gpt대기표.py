#!/usr/bin/env python3
"""gpt 대기 표 만들기 (정리 담당이 바퀴마다 다시 돌린다).

lab/claims/*.yaml 에서 상태가 '미검증'이고 메모에 'gpt 대기(<날짜·시각>부터)' 가 있는 주장을 뽑아
lab/board/_안건/gpt-대기표.csv 로 쓴다.

쓰는 법:  python3 code/정리_gpt대기표.py "2026-12-22 03:21"   (기준 시각, 한국 시간. 빼면 지금 시각)
메모의 시각 꼴(섞여 있음): '2026-12-22 02:21부터' / '12-22 00시부터' / '12-21 23시부터'.
연도가 없으면 기준 시각의 연도, '00시'는 00분으로 친다.
새 주장으로 대체된 옛 주장은 뺀다: 메모에 'gpt 기다림 끝' · '대체됨' · 'C000-00 로 대체' · '→ 대체(C000-00' 가 있는 것(2026-12-22 08:21).
'대체됨'은 메모 맨 앞에 있을 때만 옛 주장으로 본다(2026-12-22 11:21 — 메모 안에서 남의 주장을 두고 '이미 대체됨'이라 적은 C041-17 이 빠지던 것을 고침).
원천에 비공개가 섞인 주장(원천_공개 또는 원천의 '공개' 칸이 '비공개')은 'gpt 대기'라고 적혀 있어도 뺀다(여기 검증원 몫, 2026-12-22 11:21).
표는 오래 기다린 순서로 쓴다.
'gpt 대기' 뒤에 시각이 없는 주장은 표에 '시각 없음'으로 넣고 기다린 시간은 빈칸.
"""
import csv, glob, os, re, sys
from collections import Counter
from datetime import datetime

import yaml

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "lab/board/_안건/gpt-대기표.csv")
PAT = re.compile(r"gpt 대기\(\s*(?:(\d{4})-)?(\d{1,2})-(\d{1,2})\s+(\d{1,2})(?::(\d{2})|시)")


OLD = re.compile(r"gpt 기다림 끝|^대체됨|→ 대체\(C\d{3}-\d+|C\d{3}-\d+\s*(?:으)?로 대체")


def items_of(d):
    if isinstance(d, list):
        return d
    if isinstance(d, dict):
        for k in ("claims", "주장들", "주장"):
            if isinstance(d.get(k), list):
                return d[k]
    return []


def main():
    base = datetime.strptime(sys.argv[1], "%Y-%m-%d %H:%M") if len(sys.argv) > 1 else datetime.now()
    rows, old, closed = [], [], []
    for f in sorted(glob.glob(os.path.join(ROOT, "lab/claims/*.yaml"))):
        prob = os.path.basename(f)[:-5]
        for c in items_of(yaml.safe_load(open(f, encoding="utf-8"))):
            if not isinstance(c, dict):
                continue
            memo = str(c.get("메모", ""))
            if str(c.get("상태", "")).strip() != "미검증" or not re.search("gpt 대기|gpt 기다림 끝", memo):
                continue
            srcs = c.get("원천") if isinstance(c.get("원천"), list) else []
            if str(c.get("원천_공개", "")).startswith("비공개") or any(isinstance(s, dict) and s.get("공개") == "비공개" for s in srcs):
                closed.append(c.get("id", ""))
                continue
            if OLD.search(memo):
                old.append(c.get("id", ""))
                continue
            m = PAT.search(memo)
            if m:
                y = int(m.group(1) or base.year)
                start = datetime(y, int(m.group(2)), int(m.group(3)), int(m.group(4)), int(m.group(5) or 0))
                st, hrs = start.strftime("%Y-%m-%d %H:%M"), round((base - start).total_seconds() / 3600, 1)
            else:
                st, hrs = "시각 없음", ""
            src = c.get("원천") or []
            repos = []
            for s in src if isinstance(src, list) else [src]:
                r = s.get("저장소") if isinstance(s, dict) else None
                if r and r not in repos:
                    repos.append(str(r))
            text = re.sub(r"\s+", " ", str(c.get("주장", ""))).strip()[:40]
            rows.append([prob, c.get("id", ""), st, hrs, ";".join(repos), text])
    rows.sort(key=lambda r: (-(r[3] if r[3] != "" else -1), r[0], str(r[1])))  # 오래 기다린 순서
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["문제", "주장id", "기다리기시작", f"기다린시간_h(기준 {base:%Y-%m-%d %H:%M})", "원천저장소", "주장_첫40자"])
        w.writerows(rows)
    timed = [r for r in rows if r[3] != ""]
    print("전체", len(rows), "| 시각 없음", len(rows) - len(timed))
    print("대체되어 뺀 것", len(old), old)
    print("비공개 원천이라 뺀 것", len(closed), closed)
    print("문제별", dict(sorted(Counter(r[0] for r in rows).items())))
    if timed:
        mx = max(r[3] for r in timed)
        print("최장", mx, "h:", [r[1] for r in timed if r[3] == mx])
    print("12시간 넘음", sum(1 for r in timed if r[3] > 12))
    print("시각 없음 id", [r[1] for r in rows if r[3] == ""])


if __name__ == "__main__":
    main()
