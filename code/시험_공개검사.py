#!/usr/bin/env python3
"""code/공개검사.py 시험: 한글·빈칸·특수문자 이름 파일도 빠짐없이 보는가.

  python3 code/시험_공개검사.py [--검사 다른판.py] [--자리 임시폴더]
임시 git 저장소를 만들어 금지 꼴(모두 가짜)을 넣고 검사를 돌린다. 종료 코드: 0 모두 통과, 1 하나라도 실패.
금지 꼴은 이 파일에 그대로 적지 않고 이어 붙여 만든다(이 파일이 검사에 걸리지 않게).
"""
import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

키 = "gh" + "p_" + "A1b2C3d4" * 4
전화 = "-".join(["032", "000", "0000"])
휴대 = "-".join(["010", "0000", "0000"])
검사 = Path(__file__).resolve().parent / "공개검사.py"
환경 = {**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}


def 깃(자리, *명령):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t", "-c", "commit.gpgsign=false", *명령],
                   cwd=자리, check=True, capture_output=True, env=환경)


def 돌리기(자리, 상태, 파일들, 전체=False):
    """처음 커밋을 origin/main 으로 두고, 파일들을 상태(커밋/담음/안담음/고침)대로 넣은 뒤 검사한다."""
    깃(자리, "init", "-q", "-b", "main")
    (자리 / "처음.md").write_text("처음\n", encoding="utf-8")
    if 상태 == "고침":
        for 이름 in 파일들:
            p = 자리 / 이름
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("깨끗한 줄\n", encoding="utf-8")
    깃(자리, "add", "-A")
    깃(자리, "commit", "-qm", "0")
    깃(자리, "update-ref", "refs/remotes/origin/main", "HEAD")
    for 이름, 글 in 파일들.items():
        p = 자리 / 이름
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("깨끗한 줄\n" + 글 + "\n", encoding="utf-8")
    if 상태 != "안담음":
        깃(자리, "add", "-A")
    if 상태 in ("커밋", "고침"):
        깃(자리, "commit", "-qm", "1")
    r = subprocess.run([sys.executable, str(검사), *(["--all"] if 전체 else [])], cwd=자리,
                       capture_output=True, text=True, env=환경)
    return r.returncode, r.stdout + r.stderr


사례 = [  # 이름, 상태, 파일들, --all 인가, 걸려야 하는 파일들
    ("영문 이름 커밋(원래 되던 것)", "커밋", {"a.md": 키}, False, ["a.md"]),
    ("한글 이름 커밋·인증키", "커밋", {"노트.md": 키}, False, ["노트.md"]),
    ("한글 이름 담음·전화", "담음", {"노트.md": 전화}, False, ["노트.md"]),
    ("한글 이름 안 담음·휴대전화", "안담음", {"노트.md": 휴대}, False, ["노트.md"]),
    ("이미 있던 한글 파일을 고침", "고침", {"노트.md": 키}, False, ["노트.md"]),
    ("한글 폴더 아래 영문 파일", "커밋", {"자료/a.md": 키}, False, ["자료/a.md"]),
    ("--all 로 한글 이름", "커밋", {"노트.md": 키}, True, ["노트.md"]),
    ("이름에 빈칸", "커밋", {"새 노트.md": 키}, False, ["새 노트.md"]),
    ("이름에 따옴표", "커밋", {'노"트.md': 키}, False, ['노"트.md']),
    ("한글 이름 큰 파일", "커밋", {"큰것.bin": "가" * (2 * 1024 * 1024)}, False, ["큰것.bin"]),
    ("줄 안의 쪽나눔 글자 뒤", "커밋", {"노트.md": "앞\f" + 키}, False, ["노트.md"]),
    ("'++' 로 시작하는 줄", "커밋", {"노트.md": "++ " + 키}, False, ["노트.md"]),
    ("깨끗한 한글 파일은 통과", "커밋", {"노트.md": "부천 2024년 1,296관"}, False, []),
    ("깨끗한 한글 파일 --all 통과", "커밋", {"노트.md": "부천 2024년 1,296관"}, True, []),
]


def main():
    global 검사
    a = argparse.ArgumentParser()
    a.add_argument("--검사", type=Path, default=검사)
    a.add_argument("--자리", type=Path)
    x = a.parse_args()
    검사 = x.검사.resolve()
    실패 = 0
    for 이름, 상태, 파일들, 전체, 걸릴것 in 사례:
        with tempfile.TemporaryDirectory(dir=x.자리) as d:
            코드, 말 = 돌리기(Path(d), 상태, 파일들, 전체)
        됨 = 코드 == (1 if 걸릴것 else 0) and "Traceback" not in 말 and all(f"- {f}: " in 말 for f in 걸릴것)
        실패 += not 됨
        print("통과" if 됨 else "실패", "|", 이름)
    # git 이 안 되는 곳에서 "통과" 라고 하면 안 된다
    with tempfile.TemporaryDirectory(dir=x.자리) as d:
        r = subprocess.run([sys.executable, str(검사)], cwd=d, capture_output=True, text=True,
                           env={**환경, "GIT_CEILING_DIRECTORIES": str(Path(d).parent)})
    됨 = r.returncode != 0
    실패 += not 됨
    print("통과" if 됨 else "실패", "| git 저장소가 아니면 통과라고 하지 않는다")
    print(f"{len(사례) + 1}개 중 {len(사례) + 1 - 실패}개 통과")
    return 1 if 실패 else 0


if __name__ == "__main__":
    sys.exit(main())
