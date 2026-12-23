#!/usr/bin/env python3
"""P129 문지기: 앞 해 날짜로 다음 해 축제 시작일을 짚는다. 규칙은 출품/시연/내년-축제-날짜/시험.md.
쓰는 법: python3 code/P129_축제날짜_문지기.py [--gg]   (필요: pip install korean_lunar_calendar)
나온 값은 화면에만 낸다(표준데이터 값은 저장소에 싣지 않음)."""
import csv, gzip, re, sys, calendar, collections
from datetime import date, timedelta
from korean_lunar_calendar import KoreanLunarCalendar as K

def 날(s):
    n = re.sub(r"\D", "", s or "")[:8]
    try: return date(int(n[:4]), int(n[4:6]), int(n[6:]))
    except ValueError: return None
def 이름(s):
    s = re.sub(r"\([^)]*\)|\[[^\]]*\]", "", s or "")
    s = re.sub(r"제?\s*\d+\s*회|20\d\d\s*년?|\d+", "", s)
    return re.sub(r"[^가-힣A-Za-z]", "", s).lower()
def ㄱ(d): return date(d.year+1, d.month, min(d.day, calendar.monthrange(d.year+1, d.month)[1]))
def ㄴ(d): return d + timedelta(364)
def ㄷ(d):
    a = date(d.year+1, d.month, 1); a += timedelta((d.weekday()-a.weekday()) % 7 + 7*((d.day-1)//7))
    return a if a.month == d.month else a - timedelta(7)
def ㄹ(d):
    k = K(); k.setSolarDate(d.year, d.month, d.day)
    y, m, dd = k.lunarYear+1, k.lunarMonth, k.lunarDay
    for x in (dd, dd-1):
        if k.setLunarDate(y, m, x, False): return date(k.solarYear, k.solarMonth, k.solarDay)

뿌리 = "/home/claude/"
if "--gg" in sys.argv:
    칸 = ("PROMOTER_INST_NM", "FASTVL_NM", "FASTVL_BEGIN_DE", "FASTVL_END_DE")
    f = open(뿌리+"gov-lib-data/data/gg/CultureFestival/list.csv", encoding="utf-8-sig")
else:
    칸 = ("INSTT_CODE", "FSTVL_NM", "FSTVL_START_DATE", "FSTVL_END_DATE")
    f = gzip.open(뿌리+"culture-standard/data/festival/latest.csv.gz", "rt", encoding="utf-8-sig")
해 = collections.defaultdict(lambda: collections.defaultdict(set))
for r in csv.DictReader(f):
    a, b, n = 날(r[칸[2]]), 날(r[칸[3]]), 이름(r[칸[1]])
    if a and b and 0 <= (b-a).days <= 30 and len(n) >= 2: 해[(r[칸[0]], n)][a.year].add(a)
짝 = []
for k, v in 해.items():
    c = [(next(iter(v[y])), next(iter(v[y+1]))) for y in v
         if y+1 in v and len(v[y]) == len(v[y+1]) == 1 and not {y, y+1} & {2020, 2021}]
    if c: 짝.append((k, *max(c)))
N = len(짝); print("열쇠", len(해), "짝", N, dict(collections.Counter(b.year for _, _, b in 짝)))
if N:
    맞 = {g.__name__: [bool(g(a)) and abs((g(a)-b).days) <= 3 for _, a, b in 짝] for g in (ㄱ, ㄴ, ㄷ, ㄹ)}
    for g, x in 맞.items(): print(g, sum(x), f"{sum(x)/N:.1%}")
    print("하나라도", sum(map(any, zip(*맞.values()))), "달·일 똑같음", sum((a.month, a.day) == (b.month, b.day) for _, a, b in 짝))
    print("짝마다 차이(ㄴ 기준 일):", sorted((b-ㄴ(a)).days for _, a, b in 짝))
