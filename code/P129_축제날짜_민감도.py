#!/usr/bin/env python3
"""P129: 짝 수가 열쇠 정하기에 얼마나 흔들리나(결과를 본 뒤 더한 셈, 판정에는 안 씀). 화면에만 낸다."""
import csv, gzip, collections, io, contextlib, sys
sys.argv = sys.argv[:1]
sys.path.insert(0, "/home/claude/lib-innovator/code")
with contextlib.redirect_stdout(io.StringIO()):
    from P129_축제날짜_문지기 import 날, 이름, ㄱ, ㄴ, ㄷ, ㄹ
def 읽기(p): return list(csv.DictReader(gzip.open("/home/claude/"+p, "rt", encoding="utf-8-sig")))
표 = 읽기("culture-standard/data/festival/latest.csv.gz")
제주 = 읽기("culture-files/data/15041986/latest.csv.gz")
def 셈(말, 줄, 열쇠, 이, 시, 끝, 최대=30, 첫날=False):
    해 = collections.defaultdict(lambda: collections.defaultdict(set))
    for r in 줄:
        a, b, n = 날(r[시]), 날(r[끝]), 이름(r[이])
        if a and b and 0 <= (b-a).days <= 최대 and len(n) >= 2: 해[(열쇠(r), n)][a.year].add(a)
    짝 = []
    for v in 해.values():
        c = [(min(v[y]), min(v[y+1])) for y in v if y+1 in v and (첫날 or len(v[y]) == len(v[y+1]) == 1) and not {y, y+1} & {2020, 2021}]
        if c: 짝.append(max(c))
    m = [[abs((g(a)-b).days) <= 3 if g(a) else False for a, b in 짝] for g in (ㄱ, ㄴ, ㄷ, ㄹ)]
    print(말, "짝", len(짝), "맞음 ㄱㄴㄷㄹ", [sum(x) for x in m], "하나라도", sum(map(any, zip(*m))))
S = ("FSTVL_NM", "FSTVL_START_DATE", "FSTVL_END_DATE")
셈("원래", 표, lambda r: r["INSTT_CODE"], *S)
셈("이름만", 표, lambda r: "", *S)
셈("이름만·가장 이른 날", 표, lambda r: "", *S, 첫날=True)
셈("이름만·가장 이른 날·길이 100일까지", 표, lambda r: "", *S, 최대=100, 첫날=True)
셈("제주(곁)", 제주, lambda r: "", "콘텐츠명", "시작일", "종료일")
셈("제주·가장 이른 날", 제주, lambda r: "", "콘텐츠명", "시작일", "종료일", 첫날=True)
