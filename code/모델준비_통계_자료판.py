#!/usr/bin/env python3
"""통계 문항이 기댄 원천 파일의 '판'을 고정해 두고, 지금 받은 gov-lib-data 와 같은지 본다(심화 2026-12-25 09:25).

왜: 나라장터 파일(result.csv·contract.csv·works.csv)은 날마다 다시 수집되어 줄이 늘기도 줄기도 한다.
문항의 표는 만든 날의 수집본에서 센 값이라, 새 수집본으로 다시 세면 표가 달라져 멀쩡한 문항이 '불일치'로 보인다.
그래서 판마다 "어느 커밋의 어느 파일"인지 적어 두고(`모델준비/통계-자료판.json`), 다시 셀 때는 그 커밋의 파일로 센다.

쓰기
  python3 code/모델준비_통계_자료판.py <gov-lib-data 경로>
      -> 판마다 고정한 지문(git 개체 번호)과 지금 HEAD 의 지문을 견준다.
         다르면 "바뀜"으로 알리고 다시 셀 때 쓸 명령을 찍는다(종료값 0 — 문항이 틀렸다는 뜻이 아니다).
         `시험/`·`학습/` 에 통계 판이 있는데 고정 표에 없으면 종료값 1.
  python3 code/모델준비_통계_자료판.py <gov-lib-data 경로> --더하기 시험/통계-○○-1판.jsonl data/○○/파일.csv [...]
      -> 새 판을 지금 HEAD 로 고정해 표에 더한다(만드는 자리가 판을 만든 바로 그 바퀴에 돌린다).
  python3 code/모델준비_통계_자료판.py <gov-lib-data 경로> --꺼내기 시험/통계-유찰-1판.jsonl <빈 폴더>
      -> 그 판이 고정한 커밋의 원천 파일을 폴더에 꺼낸다(다시 세기·검증·감사는 이 폴더로 한다).
화면에는 판 이름·경로·지문만 찍는다(자료 값은 찍지 않는다)."""
import json, subprocess, sys
from pathlib import Path

뿌리 = Path(__file__).resolve().parents[1]
표길 = 뿌리 / "모델준비" / "통계-자료판.json"


def git(자료, *args, check=True):
    r = subprocess.run(["git", "-C", str(자료), *args], capture_output=True, text=True)
    if check and r.returncode:
        raise SystemExit(f"git {' '.join(args)} 실패: {r.stderr.strip()[:200]}")
    return r.stdout.strip() if r.returncode == 0 else None


def 지문(자료, 커밋, 경로):
    return git(자료, "rev-parse", f"{커밋}:{경로}", check=False)


def 통계판들():
    return sorted(f"{d}/{p.name}" for d in ("시험", "학습") for p in (뿌리 / "모델준비" / d).glob("통계-*.jsonl"))


def main():
    if len(sys.argv) < 2:
        print(__doc__); return 2
    자료 = Path(sys.argv[1])
    표 = json.loads(표길.read_text(encoding="utf-8")) if 표길.exists() else {"설명": "통계 판마다 고정한 gov-lib-data 커밋과 원천 지문(git 개체 번호)", "판": {}}
    머리 = git(자료, "rev-parse", "HEAD")
    if "--더하기" in sys.argv:
        i = sys.argv.index("--더하기"); 판, 경로들 = sys.argv[i + 1], sys.argv[i + 2:]
        if not (뿌리 / "모델준비" / 판).exists() or not 경로들:
            raise SystemExit("판 파일이 없거나 원천 경로를 주지 않았다")
        원천 = {}
        for 경 in 경로들:
            g = 지문(자료, 머리, 경)
            if not g: raise SystemExit(f"원천 경로가 없다: {경}")
            원천[경] = g
        표["판"][판] = {"커밋": 머리, "원천": 원천}
        표길.write_text(json.dumps(표, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"고정: {판} @ {머리[:7]} ({len(원천)}곳)"); return 0
    if "--꺼내기" in sys.argv:
        i = sys.argv.index("--꺼내기"); 판, 폴더 = sys.argv[i + 1], Path(sys.argv[i + 2])
        적힌 = 표["판"][판]; 폴더.mkdir(parents=True, exist_ok=True)
        if git(자료, "cat-file", "-t", 적힌["커밋"], check=False) is None:
            git(자료, "fetch", "--depth", "1", "origin", 적힌["커밋"])
        for 경 in 적힌["원천"]:
            종류 = git(자료, "cat-file", "-t", f"{적힌['커밋']}:{경}")
            이름들 = [경] if 종류 == "blob" else [f"{경}/{x}" for x in git(자료, "ls-tree", "-r", "--name-only", f"{적힌['커밋']}:{경}").split("\n")]
            for 이름 in 이름들:
                곳 = 폴더 / 이름; 곳.parent.mkdir(parents=True, exist_ok=True)
                곳.write_bytes(subprocess.run(["git", "-C", str(자료), "show", f"{적힌['커밋']}:{이름}"], capture_output=True, check=True).stdout)
        print(f"꺼냄: {판} @ {적힌['커밋'][:7]} -> {폴더}"); return 0
    빠짐 = [p for p in 통계판들() if p not in 표["판"]]
    없는판 = [p for p in 표["판"] if not (뿌리 / "모델준비" / p).exists()]
    바뀜 = 0
    for 판, 적힌 in sorted(표["판"].items()):
        다른곳 = [경 for 경, g in 적힌["원천"].items() if 지문(자료, 머리, 경) != g]
        if 다른곳:
            바뀜 += 1
            print(f"바뀜: {판} — 고정 {적힌['커밋'][:7]}, 지금 받은 판과 다른 원천 {len(다른곳)}곳: {', '.join(다른곳)}")
            print(f"      다시 셀 때: python3 code/모델준비_통계_자료판.py <gov-lib-data> --꺼내기 {판} <빈 폴더>")
    print(f"통계 판 {len(표['판'])} · 지금 받은 판(HEAD {머리[:7]})과 원천이 달라진 판 {바뀜} · 고정 표에 없는 판 {len(빠짐)} · 표에만 있고 파일이 없는 판 {len(없는판)}")
    for p in 빠짐: print(f"  고정 표에 없음: {p}  (--더하기 로 고정할 것)")
    for p in 없는판: print(f"  파일 없음: {p}")
    return 1 if 빠짐 else 0


if __name__ == "__main__":
    sys.exit(main())
