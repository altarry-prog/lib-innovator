"""P128 문지기: 보령시 도서관 자원봉사 신청 자료에서 '빈 날'을 세고 쉬운 방법 셋을 잰다.
정의는 출품/시연/봉사자-빈-날-미리-알림/시험.md. 쓰는 법: python3 code/P128_봉사자빈날.py [자료 경로]"""
import csv, datetime as D, gzip, io, random, sys
길 = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/culture-files/data/15039886/latest.csv.gz"
줄 = list(csv.DictReader(io.StringIO(gzip.open(길, "rt", encoding="utf-8-sig").read())))
관들 = ("중앙도서관", "죽정도서관")
있음 = {(r["도서관구분"], D.date.fromisoformat(r["신청일"])) for r in 줄}
상반휴일 = {D.date(2019, *x) for x in [(1,1),(2,4),(2,5),(2,6),(3,1),(5,5),(5,6),(6,6)]}
휴일 = {D.date(2019, *x) for x in [(8,15),(9,12),(9,13),(9,14),(10,3),(10,9),(12,25)]}
def 날들(a, b):
    while a < b:
        yield a
        a += D.timedelta(1)
처음, 가름, 끝 = D.date(2019,1,1), D.date(2019,7,1), D.date(2020,1,1)
쉬는 = {(g, w) for g in 관들 for w in range(7)
       if sum((g, d) in 있음 for d in 날들(처음, 가름) if d.weekday() == w) < 3}
def 여는(g, d): return d not in 휴일 and d not in 상반휴일 and (g, d.weekday()) not in 쉬는
시험 = [(g, d) for g in 관들 for d in 날들(가름, 끝) if 여는(g, d)]
빈 = lambda g, d: (g, d) not in 있음
def 앞(g, d): return [빈(g, x) for x in 날들(처음, d.replace(day=1)) if 여는(g, x) and x.weekday() == d.weekday()]
방법 = {
    "요일 몫": lambda g, d: sum(앞(g, d)) / len(앞(g, d)),
    "최근 여덟 번": lambda g, d: sum(앞(g, d)[-8:]),
    "주중 먼저": lambda g, d: int(d.weekday() < 5),
}
n = len(시험); 정답 = sum(빈(*u) for u in 시험); k = round(n * .2)
print("쉬는 요일로 본 것(0=월):", sorted(쉬는))
print(f"여는 날 {n}, 빈 날 {정답}, 몫(무작위) {정답/n:.1%}, 짚는 수 {k}")
for g in 관들:
    u = [x for x in 시험 if x[0] == g]; print(" ", g, len(u), sum(빈(*x) for x in u))
for 이름, f in 방법.items():
    r = random.Random(20261223); 순 = sorted(시험, key=lambda u: (-f(*u), r.random()))
    맞 = sum(빈(*u) for u in 순[:k]); print(f"{이름}: {맞}/{k} = {맞/k:.1%}")
