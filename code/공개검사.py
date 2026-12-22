#!/usr/bin/env python3
"""공개 검사: push 하기 전에, 올리려는 내용에 공개하면 안 되는 것이 섞였는지 본다.

  python3 code/공개검사.py            # origin/main 과 견주어 새로 더해진 줄만 검사
  python3 code/공개검사.py --all      # 저장소 전체 검사
종료 코드: 0 통과, 1 막힘. 막히면 그 내용을 빼고 다시 돌린다.
"""
import os
import re
import subprocess
import sys
from pathlib import Path

막음 = [
    ("인증키", r"\b(ghp|gho|ghu|ghs|ghr|github_pat)_[A-Za-z0-9_]{20,}"),
    ("인증키", r"\bsk-(ant-)?[A-Za-z0-9_\-]{20,}"),
    ("인증키", r"-----BEGIN (RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    ("인증키", r"(?i)\b(authKey|serviceKey|api_?key|access_token|token)=(?!\*\*\*|\{KEY\}|<|\[|\$)[A-Za-z0-9%+/=_\-]{16,}"),
    ("주민등록번호", r"\b\d{2}(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])-[1-4]\d{6}\b"),
    ("휴대전화", r"\b01[016789]-\d{3,4}-\d{4}\b"),
    ("전화번호", r"\b0\d{1,2}-\d{3,4}-\d{4}\b"),
    ("전자우편", r"\b[A-Za-z0-9._%+\-]+@(?!example\.|users\.noreply\.github\.com)[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b"),
    ("좌표", r"\b3[3-8]\.\d{5,}\s*[,\t ]\s*12[4-9]\.\d{5,}\b"),
]
막음 = [(이름, re.compile(식)) for 이름, 식 in 막음]
큰파일 = 5 * 1024 * 1024  # 5MB 넘는 파일은 저장소에 넣지 않는다
긴인용 = 400              # 인용(>) 한 줄이 이보다 길면 원문 옮기기로 본다
본문 = {".md", ".txt", ".json", ".jsonl", ".yaml", ".yml", ".py", ".csv", ".html", ".toml", ""}


def 실행(*명령, 실패해도=False):
    r = subprocess.run(명령, capture_output=True)
    if r.returncode and not 실패해도:  # git 이 안 되면 "통과"가 아니라 멈춤
        sys.exit(f"공개 검사를 못 함 — {' '.join(명령[:3])}: {os.fsdecode(r.stderr).strip()[:200]}")
    return r.stdout


def 파일목록(*명령):
    """-z 로 받는다. 안 그러면 git 이 한글 이름을 "\\355..." 꼴로 바꿔 적어 파일을 못 찾는다."""
    return [os.fsdecode(f) for f in 실행(*명령, "-z").split(b"\0") if f]


def 안담은_파일():
    return 파일목록("git", "ls-files", "--others", "--exclude-standard")


def 파일_줄(파일):
    p = Path(파일)
    if p.suffix.lower() in 본문 and p.is_file():
        for 줄 in p.read_text(encoding="utf-8", errors="replace").split("\n"):
            yield 파일, 줄


def 더해진_줄():
    """origin/main 뒤로 더해진 줄(커밋한 것과 아직 안 한 것 모두)."""
    기준 = "origin/main" if 실행("git", "rev-parse", "--verify", "-q", "origin/main", 실패해도=True).strip() else "HEAD"
    뿌리 = os.fsdecode(실행("git", "rev-parse", "--show-toplevel")).strip()
    for 파일 in 파일목록("git", "diff", "--name-only", "--no-renames", "--diff-filter=d", 기준):
        본것 = 실행("git", "--literal-pathspecs", "-C", 뿌리, "diff", "--unified=0", "--no-color", "--no-ext-diff", "--no-renames", 기준, "--", 파일)
        속 = False  # 첫 @@ 앞은 머리말
        for 줄 in 본것.decode("utf-8", errors="replace").split("\n"):
            if 줄.startswith("@@"):
                속 = True
            elif 속 and 줄.startswith("+"):
                yield 파일, 줄[1:]
    for 파일 in 안담은_파일():
        yield from 파일_줄(파일)


def 전체_줄():
    for 파일 in 파일목록("git", "ls-files"):
        yield from 파일_줄(파일)


def main():
    걸림 = []
    for 파일, 줄 in (전체_줄() if "--all" in sys.argv else 더해진_줄()):
        if 파일 == "code/공개검사.py":
            continue
        for 이름, 식 in 막음:
            if 식.search(줄):
                걸림.append((파일, 이름))
        if 줄.lstrip().startswith(">") and len(줄) > 긴인용:
            걸림.append((파일, "긴 인용(원문 옮기기 의심)"))
    목록 = 파일목록("git", "ls-files") + 안담은_파일()
    for 파일 in 목록:
        p = Path(파일)
        if p.is_file() and p.stat().st_size > 큰파일:
            걸림.append((파일, "큰 파일(5MB 초과)"))
    if not 걸림:
        print("공개 검사 통과")
        return 0
    print("공개 검사 막힘 — 아래를 빼고 다시 돌린다(걸린 내용은 찍지 않는다):")
    for 파일, 이름 in sorted(set(걸림)):
        print(f"- {파일}: {이름}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
