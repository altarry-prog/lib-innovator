#!/usr/bin/env python3
"""한 과제 견줌 채점: 답.csv 를 열쇠와 맞대 찾은 수·헛짚음을 센다.

  python3 채점.py --방 <방 폴더> --열쇠 <열쇠 폴더>          # 방 이름으로만 보인다(어느 쪽인지 안 보임)
  python3 채점.py --방 <방 폴더> --열쇠 <열쇠 폴더> --열기 --뺄것 <파일>   # 어느 쪽인지 열고 통과선.md 대로 판정
첫 번째를 돌리면 열쇠 폴더에 헛목록.csv(방 이름 없음)가 생긴다. 새 에이전트가 "판정" 칸을 채운 것을 --뺄것 으로 준다.
"""
import argparse, csv, json, re, sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
from 인용 import 글, 열쇠, 인용들, 조례안인용들


def 고르게(말):
    """'「도서관법」 제 4조 2항' 처럼 적어도 읽는다. 못 읽으면 None."""
    말 = re.sub(r"[\s「」]|도서관법", "", 말 or "")
    m = re.match(r"제?(\d+)조(?:의(\d+))?(?:제?(\d+)항)?(?:제?(\d+)호)?(?:([가-하])목)?", 말)
    return (m[1] + ("의" + m[2] if m[2] else ""), m[3], m[4], m[5]) if m else None


def 인용목록(방):
    """조례 사본에 실제로 있는 인용: [(파일, 줄, 조문)]"""
    것 = []
    for p in sorted((방 / "조례").glob("*.md")):
        t = p.read_text(encoding="utf-8")
        것 += [(p.name, t.count("\n", 0, m.start()) + 1, 열쇠(m)) for m in 인용들(t) + 조례안인용들(t)]
    return 것


def 짝찾기(줄, 목록, 쓴것, 심은):
    """답 한 줄이 가리키는 인용의 번호. 조문이 같고 줄이 2 안쪽 → 같은 파일에 그 조문이 하나뿐 → 그 줄의 인용이 하나뿐."""
    파일 = Path((줄.get("파일") or "").strip()).name
    if re.fullmatch(r"\d{1,3}", 파일):
        파일 = f"{int(파일):03d}.md"
    수 = re.search(r"\d+", 줄.get("줄") or "")
    번 = int(수[0]) if 수 else None
    조문 = 고르게(줄.get("인용"))
    여기 = [i for i, x in enumerate(목록) if x[0] == 파일]
    같은 = [i for i in 여기 if 목록[i][2] == 조문]
    가까운 = [i for i in 같은 if 번 is not None and abs(목록[i][1] - 번) <= 2]
    if 가까운:
        return min(가까운, key=lambda i: (i in 쓴것, i not in 심은, abs(목록[i][1] - 번)))
    if len(같은) == 1:
        return 같은[0]
    그줄 = [i for i in 여기 if 목록[i][1] == 번]
    return 그줄[0] if len(그줄) == 1 else None


def 채점(방, 답들, 뺄것=()):
    목록 = 인용목록(방)
    심은 = {}
    for d in 답들:
        i = next(i for i, x in enumerate(목록) if x[0] == d["파일"] and x[1] == d["줄"] and 글(x[2]) == d["심은것"] and i not in 심은)
        심은[i] = d
    길 = 방 / "답.csv"
    if not 길.is_file():
        return {"답": "없음", "찾음": 0, "헛짚음": 0, "고침맞음": 0, "겹침": 0, "못읽음": 0, "헛": [], "놓침": list(심은.values())}
    찾음, 헛, 고침, 겹침, 못읽음 = set(), [], 0, 0, 0
    본것 = set()
    글월 = 길.read_text(encoding="utf-8-sig", errors="replace")
    읽기 = csv.DictReader(글월.splitlines())
    읽기.fieldnames = [(f or "").strip() for f in 읽기.fieldnames or []]
    if not {"파일", "줄", "인용"} <= set(읽기.fieldnames):
        return {"답": "양식 깨짐", "찾음": 0, "헛짚음": 0, "고침맞음": 0, "겹침": 0, "못읽음": 0, "헛": [], "놓침": list(심은.values())}
    for 줄 in 읽기:
        i = 짝찾기(줄, 목록, 본것, 심은)
        if i is None:
            못읽음 += 1  # 어느 인용인지 알 수 없는 줄도 헛짚음으로 센다
            헛.append((줄.get("파일") or "", 줄.get("줄") or "", 줄.get("인용") or "", 줄.get("까닭") or ""))
        elif i in 본것:
            겹침 += 1
        else:
            본것.add(i)
            if i in 심은:
                찾음.add(i)
                고침 += 글(고르게(줄.get("고칠조문")) or ("0", None, None, None)) == 심은[i]["원래"]
            else:
                헛.append((목록[i][0], str(목록[i][1]), 글(목록[i][2]), 줄.get("까닭") or ""))
    전 = len(헛)
    헛 = [x for x in 헛 if x[:3] not in 뺄것]
    return {"답": "냄", "뺀것": 전 - len(헛), "찾음": len(찾음), "헛짚음": len(헛), "고침맞음": 고침, "겹침": 겹침, "못읽음": 못읽음,
            "헛": 헛, "놓침": [d for i, d in 심은.items() if i not in 찾음]}


def 판정(값, 심은수):
    """통과선.md 3절 그대로. 값 = {'맨': [(찾음, 헛짚음), ...], '틀': [...]}"""
    평균 = lambda 쪽, j: sum(x[j] for x in 값[쪽]) / len(값[쪽])
    벌어짐 = max(abs(값[쪽][0][0] - 값[쪽][1][0]) for 쪽 in 값)
    차 = 평균("틀", 0) - 평균("맨", 0)
    헛차 = 평균("틀", 1) - 평균("맨", 1)
    선 = 심은수 / 6
    print(f"찾은 수 평균: 맨 {평균('맨', 0)} · 틀 {평균('틀', 0)} (차이 {차:+}) / 같은 쪽 두 명 차이의 큰 값 {벌어짐}")
    print(f"헛짚음 평균: 맨 {평균('맨', 1)} · 틀 {평균('틀', 1)} (차이 {헛차:+})")
    if -차 >= 선 and -차 > 벌어짐:
        return "진다"
    if 평균("맨", 0) >= 심은수 * 11 / 12:
        return "천장(과제가 쉬워 판정 안 함)"
    if 차 >= 선 and 차 > 벌어짐:
        return "낫다" if 헛차 <= 0 else "가를 수 없음(더 찾았지만 더 헛짚음)"
    return "가를 수 없음"


def main():
    a = argparse.ArgumentParser()
    a.add_argument("--방", required=True, type=Path)
    a.add_argument("--열쇠", required=True, type=Path)
    a.add_argument("--열기", action="store_true")
    a.add_argument("--뺄것", type=Path, help="헛목록.csv 의 판정 칸에 '원래 틀림'이라고 적은 줄은 헛짚음에서 뺀다")
    a = a.parse_args()
    열 = json.loads((a.열쇠 / "열쇠.json").read_text(encoding="utf-8"))
    수 = len(열["심은것"])
    뺄것 = set()
    if a.뺄것:
        뺄것 = {(r["파일"], r["줄"], r["인용"]) for r in csv.DictReader(open(a.뺄것, encoding="utf-8-sig")) if r["판정"].strip() == "원래 틀림"}
    결과 = {p.name: 채점(p, 열["심은것"], 뺄것) for p in sorted(a.방.iterdir()) if p.is_dir()}
    if a.열기 and len(결과) != 4:
        sys.exit("방이 넷이 아니다")
    print(f"심은 곳 {수} · 인용 모두 {열['인용수']}")
    print("| 방 | 답 | 찾은 수 | 헛짚음 | 고칠 조문까지 맞음 | 겹친 줄 | 원래 틀려 뺀 것 |\n|---|---|---|---|---|---|---|")
    for 방, r in 결과.items():
        print(f"| {방} | {r['답']} | {r['찾음']} | {r['헛짚음']} | {r['고침맞음']} | {r['겹침']} | {r.get('뺀것', 0)} |")
    모음 = {}
    for r in 결과.values():
        for x in r["헛"]:
            모음.setdefault(x[:3], []).append(x[3])
    if not a.뺄것:
        with open(a.열쇠 / "헛목록.csv", "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["파일", "줄", "인용", "까닭", "판정"])
            for x, 까닭 in sorted(모음.items()):
                w.writerow([*x, " / ".join(까닭), ""])
        print(f"심지 않았는데 짚은 곳 {len(모음)}가지 → {a.열쇠 / '헛목록.csv'}")
    if a.열기:
        자리 = json.loads((a.열쇠 / "자리.json").read_text(encoding="utf-8"))
        print("\n열쇠를 엶:", 자리)
        값 = {쪽: [(결과[b]["찾음"], 결과[b]["헛짚음"]) for b in 결과 if 자리[b] == 쪽] for 쪽 in ("맨", "틀")}
        print("판정:", 판정(값, 수))
        for 방, r in 결과.items():
            for d in r["놓침"]:
                print(f"놓침 {방}({자리[방]}): {d['파일']} {d['줄']}줄 [{d['갈래']}] {d['심은것']} ← {d['원래']}")


if __name__ == "__main__":
    main()
