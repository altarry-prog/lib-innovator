#!/usr/bin/env python3
"""법규 글의 '낱말 안 빈칸' 규칙을 바꿔 가며 C062·C049 값을 다시 낸다. 정의: lab/board/P049/정의_1421.md 2절
쓰는 법: python3 code/P049_빈칸규칙_1421.py 가|나|다 [P062_1121|P062_1221|P049_1321]  (자료 저장소 폴더는 /home/claude)"""
import os, re, runpy, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ver, what = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'P062_1221'
sys.argv = [sys.argv[0]]
import P062_방별시각_1121 as p
WORDS = '평일 주말 공휴일 휴관일 월요일 화요일 수요일 목요일 금요일 토요일 일요일 하절기 동절기 자료실 열람실 학습실 독서실 공부방 대출실 도서관'.split()
SP = r'[^\S\n]*'
Q = re.compile(r'(?<![가-힣])(?:' + '|'.join(SP.join(w) for w in WORDS) + r')(?=[은는이가을를의과와및에로도]?(?![가-힣]))')
if ver == '가':        # 빈칸을 전혀 봐주지 않음
    p.DAY = re.compile(p.DAY.pattern.replace(r'평\s*일', '평일'))
    p.SEA = re.compile(p.SEA.pattern.replace(r'하\s*절\s*기|동\s*절\s*기', '하절기|동절기'))
    p.ROOM = re.compile(p.ROOM.pattern.replace(r'자\s*료\s*실|열\s*람\s*실', '자료실|열람실'))
elif ver == '다':      # 먼저 지운다
    old, n = p.body, [0]
    def body(path):
        def f(m):
            s = re.sub(r'\s', '', m.group()); n[0] += s != m.group(); return s
        return Q.sub(f, old(path))
    p.body = body
print('판', ver, what)
if what == 'P062_1121': p.main()
else: runpy.run_path(os.path.join(HERE, {'P062_1221': 'P062_어느쪽도아님_1221.py', 'P049_1321': 'P049_네벌비교_1321.py'}[what]), run_name='__main__')
if ver == '다': print('빈칸을 지운 자리(글을 읽을 때마다 셈)', n[0], file=sys.stderr)
