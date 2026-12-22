"""검증원-1 2026-12-23 08:21 — C105-01~05 를 주장 문장과 원천만 보고 다시 셈한다.
쓰기: python3 -I 검증_검증원-1_0821.py <2022/·2024/ 가 든 폴더> <값을 적을 비공개 임시 파일>
이용조건 "확인 필요" 자료라 화면에는 맞음/틀림만 찍고, 값은 둘째 인자의 파일(저장소 밖)에만 적는다."""
import hashlib, math, os, random, re, sys
import pandas as pd

곳, 밖 = sys.argv[1:3]
if os.path.realpath(밖).startswith(os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")) + "/"):
    sys.exit("값 파일은 저장소 밖에 둔다")
적 = open(밖, "w", encoding="utf-8")
def 값(*a): print(*a, file=적)
def 판(이름, 참): print(이름, "맞음" if 참 else "틀림"); 값(이름, bool(참))
sha = lambda s: hashlib.sha256(("P105|" + s).encode("utf-8")).hexdigest()

def 표(해, 열쇠):
    조각 = []
    for f in sorted(x for x in os.listdir(f"{곳}/{해}") if x.endswith(".csv")):
        d = pd.read_csv(f"{곳}/{해}/{f}", dtype=str, keep_default_na=False, encoding="utf-8-sig")
        d["파일"] = f[:-4]; 조각.append(d)
    d = pd.concat(조각, ignore_index=True).fillna("")
    d = d.apply(lambda s: s.str.strip())
    값(해, "줄", len(d), "빈 열쇠", (d[열쇠] == "").sum())
    return d.drop_duplicates(열쇠, keep="first").set_index(열쇠, drop=False)
def 수(s): return pd.to_numeric(s.str.replace(",", ""), errors="coerce").fillna(0.0)

a, b = 표(2022, "번호"), 표(2024, "도서관일련번호")
U, L, B, N = "이용자수_연간총이용자수", "연간도서대출권수", "작년한해도서관예산현황_합계", "도서자료인쇄_연간증가장서수"

# C105-01
판("01 관 수", len(b) == 6830)
빠짐 = ~a.index.isin(b.index)
새 = b[~b.index.isin(a.index)]
연 = 수(새["개관년도"])
for 이름, m in [("빈 개관년도 뺌", (연 > 0) & (연 <= 2021)), ("빈칸도 셈", 연 <= 2021)]:
    r = m.sum() / 빠짐.sum(); 값("되돌아옴/빠짐", 이름, m.sum(), 빠짐.sum(), r)
    판("01 비 " + 이름, .10 < r < .50)

# 멈춤·몫
영 = b.index[(수(b["연간대출도서수"]) == 0) & (수(b["연간평균이용자수"]) == 0)]
a["빠짐"] = 빠짐; a["멈춤"] = 빠짐 | a.index.isin(영)
a["몫"] = [int(sha(f)[:8], 16) % 2 for f in a["파일"]]
a["동점"] = [sha(k) for k in a.index]
a["줄번호순"] = [sha("섞기" + k) for k in a.index]
값("지역 != 파일 앞", (a["지역"] != a["파일"].str.split("-").str[0]).sum(), "빈 지역", (a["지역"] == "").sum())
for c in (U, L, B, N): a["#" + c] = 수(a[c])
시, 배 = a[a["몫"] == 0].copy(), a[a["몫"] == 1].copy()
값("후보/시험/배움", len(a), len(시), len(배), "멈춤", 시["멈춤"].sum(), 배["멈춤"].sum())

def 짚기(d, 차례):
    """차례: 작은 값이 먼저인 칸 이름들."""
    고름 = []
    for _, g in d.groupby("지역"):
        고름 += list(g.sort_values(차례, kind="stable").index[: (len(g) + 9) // 10])
    return 고름
율 = lambda d, p, 답="멈춤": d.loc[p, 답].mean()
def 무작위(d, 답="멈춤"):
    x = [((len(g) + 9) // 10, g[답].mean(), g[답].sum()) for _, g in d.groupby("지역")]
    n = sum(k for k, *_ in x)
    return sum(k * r for k, r, _ in x) / n, sum(min(k, s) for k, _, s in x) / n

# C105-02
쉬운 = {}
for 답 in ("멈춤", "빠짐"):
    u, m, l = (율(시, 짚기(시, ["#" + c, "동점"]), 답) for c in (U, B, L))
    r, 최고 = 무작위(시, 답); 쉬운[답] = max(u, m, l)
    값(답, "이용자", u, "예산", m, "대출", l, "무작위", r, "가장 좋을 때", 최고)
    판(f"02 차례({답})", u > m > l > r)
    if 답 == "멈춤":
        판("02 무작위 두 배", u > 2 * r); 판("02 절반 넘게 안 멈춤", u < .5 and m < .5 and l < .5)
        판("02 틈 10%p", 최고 - u > .10)

# C105-03
g = 시.groupby("지역")
멀쩡 = (시["#" + U] >= g["#" + U].transform("median")) & (시["#" + L] >= g["#" + L].transform("median")) & 시["멈춤"]
r = 멀쩡.sum() / 시["멈춤"].sum(); 값("멀쩡해 보이던", 멀쩡.sum(), r)
판("03 몫", .10 <= r <= .20)
빈 = a[a[L] == ""]; 값("빈 대출", len(빈), 빈["외부도서대출여부"].value_counts().to_dict())
판("03 빈 대출은 모두 불가능", len(빈) > 0 and (빈["외부도서대출여부"] == "불가능").all())

# C105-04 (순위의 두 배를 정수로 더해 소수 오차가 동점을 깨지 않게)
for 칸 in (U, L, B, N): a["순" + 칸] = (a.groupby("지역")["#" + 칸].rank(method="average") * 2).round().astype(int)
a["손식"] = sum(a["순" + c] for c in (U, L, B, N))
배 = a[a["몫"] == 1]
p, q = 짚기(배, ["손식", "동점"]), 짚기(배, ["#" + U, "동점"])
차 = 율(배, p) - 율(배, q); 값("손식", 율(배, p), "이용자", 율(배, q), "차", 차)
판("04 높고 5%p 안", 0 < 차 < .05)
def 묶음차(p, q, d, 뽑기, 씨=105, 번=1000):
    곳들 = sorted(d["파일"].unique()) ; R = random.Random(씨)
    def 셈(x):
        t = d.loc[x].groupby("파일")["멈춤"].agg(["sum", "size"]); return {f: (int(s), int(n)) for f, s, n in t.itertuples()}
    P, Q = 셈(p), 셈(q); 나옴 = []
    for _ in range(번):
        고 = R.choices(곳들, k=len(곳들)) if 뽑기 == "choices" else [R.choice(곳들) for _ in 곳들]
        s = [sum(T.get(f, (0, 0))[i] for f in 고) for T in (P, Q) for i in (0, 1)]
        나옴.append(s[0] / s[1] - s[2] / s[3])
    나옴.sort(); return 나옴[24], 나옴[25]
for 뽑기 in ("choices", "choice"):
    x = 묶음차(p, q, 배, 뽑기); 값("2.5%", 뽑기, x); 판("04 2.5% 값 < 0 " + 뽑기, max(x) < 0)

# C105-05
시 = a[a["몫"] == 0].copy()
S, V = "인력현황및교육현황_직원수_직원배치", "인력현황및교육현황_자원봉사자수_봉사자배치"
지원, 장서, 잡지 = "공공도서관과연계_지자체및공공도서관으로부터지원여부", "도서자료인쇄_현재총보유장서수", "연속간행물인쇄_현재총보유연속간행물수"
프, 관리 = "독서및문화프로그램_실시여부", "대출도서관리현황_대출도서관리방법"
def 단(x, *짝, 끝=0):
    for 위, 점 in 짝:
        if x <= 위: return 점
    return 끝
def 읽(r):
    def n(c):
        try: x = float(r[c].replace(",", ""))
        except ValueError: return 0.0
        return max(x, 0.0) if math.isfinite(x) else 0.0
    return n
def 가1(r):
    n = 읽(r); s = 단(n(U), (0, 6), (100, 5), (300, 4), (700, 3), (1500, 2), (3000, 1))
    s += 단(n(L), (0, 3), (50, 2.5), (200, 1.5), (1000, .5))
    s += 단(n(B), (0, 3), (5e5, 2), (2e6, 1), (1e7, .5)) + 단(n(N), (0, 2.5), (50, 1.5), (100, 1), (300, .5))
    s += 1.5 * (n(S) + n(V) == 0) + 3 * (r["설립주체"] != "공립") + 1.5 * (r[지원] != "그렇다") + 1.5 * (r[프] != "실시")
    s += (r["PC현황유무"] != "있다") + (r[관리] != "전용프로그램 사용") + 단(n(장서), (1500, 1), (3000, .5))
    try: s += .5 * (float(r["건물면적"].replace(",", "")) < 50)
    except ValueError: pass
    return s - (n("개관년도") >= 2022)
def 가2(r):
    n = 읽(r); s = 3 * (r["설립주체"] == "사립") + 단(n(U), (0, 3), (300, 2), (800, 1.3), (1500, .7))
    s += 단(n(L), (0, 2), (50, 1.6), (200, 1), (600, .5)) + 단(n(B), (0, 2.5), (1e6, 1.6), (3e6, .8), (1e7, .3))
    s += 1.5 * (r[지원] != "그렇다") + 단(n(N), (0, 1.5), (50, .9), (100, .5)) + (r[프] != "실시") + (r["PC현황유무"] != "있다")
    s += .6 * (n(S) == 0) + 단(n(V), (0, .6), (2, .3)) + (r[관리] != "전용프로그램 사용")
    s += 단(n(장서), (1500, .8), (3000, .5), (5000, .2)) + .5 * (n(잡지) == 0)
    x = n("건물면적"); s += .5 if 0 < x < 50 else .3 if 50 <= x < 100 else 0
    return round(s, 1)
def 가3(r):
    n = 읽(r); lg = lambda x: max(0, 1 - math.log10(1 + x) / 4)
    s = 20 * lg(n(U)) + 8 * (n(U) == 0) + 12 * lg(n(L))
    x = n(B); s += 14 if x == 0 else 8 if x < 1e6 else 4 if x < 5e6 else 0
    s += 단(n(N), (0, 12), (50, 6), (100, 3)) + 10 * (r["설립주체"] == "사립") + 8 * (r[지원] != "그렇다")
    s += 0 if n(S) > 0 else 3 if n(V) > 0 else 8
    s += 7 if r[프] != "실시" else 4 * (n("독서프로그램수및참가자수_실시횟수") + n("문화프로그램수및참가자수_실시횟수") == 0)
    s += 5 * (r["PC현황유무"] != "있다") + 단(n(장서), (1500, 4), (3000, 2)) + 4 * (r["외부도서대출여부"] != "가능")
    s += 4 * (r[관리] != "전용프로그램 사용") + 2 * (n("개관년도") >= 2016) + 2 * (n(잡지) == 0)
    return s
시["#장서"] = 수(시[장서])
for 이름, 식, 다음 in [("가1", 가1, [U, L, B]), ("가2", 가2, [U, B, L]), ("가3", 가3, [U, B])]:
    시["뒤집은점수"] = [-식(r) for r in 시.to_dict("records")]
    x = 율(시, 짚기(시, ["뒤집은점수"] + ["#" + c for c in 다음] + ["#장서", "줄번호순"]))
    y = 율(시, 짚기(시, ["뒤집은점수", "동점"]))
    값(이름, x, "동점을 해시로", y, "쉬운 방법 최고", 쉬운["멈춤"], "틈", x - 쉬운["멈춤"])
    판("05 " + 이름, x - 쉬운["멈춤"] > .05)
for c in ("설립주체", 지원, 프, "PC현황유무", 관리, "외부도서대출여부"): 값(c, 시[c].value_counts().to_dict())
