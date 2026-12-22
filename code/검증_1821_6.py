#!/usr/bin/env python3
"""검증원 6 (2026-12-22 18:21 바퀴): C066-16·17, C072-07(기계 값), C074-04(기계 값)·05·06 을 정의 글만 보고 다시 센다.
원천은 모두 공개. 책 제목·관 이름은 찍지 않는다. 쓰기: python3 검증_1821_6.py [66|72|74]"""
import csv, gzip, glob, hashlib, html, io, itertools, json, os, random, re, sys, unicodedata
from collections import Counter, defaultdict
from datetime import date, timedelta
import numpy as np

CF = "/home/claude/culture-files/data/"
LAB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lab", "board")
csv.field_size_limit(10**9)


def 읽기(p):
    f = gzip.open(p, "rb") if p.endswith("gz") else open(p, "rb")
    with f:
        return list(csv.DictReader(io.StringIO(f.read().decode("utf-8-sig"), newline="")))


def p66():
    줄 = 읽기(CF + "15089207/latest.csv.gz")
    print("신청 줄", len(줄))
    갈 = {r["도서관명"]: r for r in 읽기(LAB + "/P067/관갈래.csv")}
    공 = [r["도서관명"] for r in 읽기(LAB + "/P066/공공41.csv")]
    건 = defaultdict(Counter)
    for r in 줄:
        건[r["도서관명"]][date.fromisoformat(r["신청일자"][:10])] += 1
    구 = {g: 갈[g]["구군"] for g in 공}
    기 = {}
    for g in 공:
        기[g] = "교육청" if 갈[g]["운영주체"] == "교육청" else ("기념사업회" if g.startswith("2·28") else 구[g])
    print("관", len(공), "기관", len(set(기.values())), "기관별 관 수", sorted(Counter(기.values()).values()))
    표 = {}
    for r in 읽기("/home/claude/culture-standard/data/lbrry/latest.csv.gz"):
        if "대구" in "".join(str(v) for v in list(r.values())):
            표.setdefault(r.get("LBRRY_NM", "").replace(" ", ""), set()).add(r.get("OPER_INSTITUTION_NM"))
    이 = {g: 표[g.replace(" ", "")] for g in 공 if g.replace(" ", "") in 표}
    묶 = defaultdict(set)
    for g, v in 이.items():
        묶[기[g]] |= v
    print("표준데이터에 이름 그대로 이어진 관", len(이), "기관마다 운영기관명 가짓수", sorted(len(v) for v in 묶.values()))
    철들 = range(2021, 2026)

    def 끊김(L):
        out = {}
        for Y in 철들:
            날 = [date(Y, 7, 1) + timedelta(i) for i in range((date(Y + 1, 6, 30) - date(Y, 7, 1)).days + 1)]
            d = {}
            for g in sorted(공):
                c = 건[g]
                if sum(c[x] for x in 날) < 300 or not (min(k for k in c if c[k]) < 날[0] and max(k for k in c if c[k]) > 날[-1]):
                    continue
                n, m = Counter(), Counter()
                for x in 날:
                    if x.month not in (12, 1):
                        n[x.weekday()] += 1
                        m[x.weekday()] += c[x] > 0
                a = {w: (m[w] + .5) / (n[w] + 1) for w in range(7)}
                bits = 0; i = 0
                while i < len(날):
                    if c[날[i]]:
                        i += 1; continue
                    j = i; pr = float(len(날))
                    while j < len(날) and not c[날[j]]:
                        pr *= 1 - a[날[j].weekday()]; j += 1
                    if j - i >= L and pr < .01:
                        for k in range(i, j):
                            bits |= 1 << k
                    i = j
                d[g] = bits
            겨 = sum(1 << i for i, x in enumerate(날) if x.month in (12, 1))
            out[Y] = (d, 겨)
        return out

    def 모두(자, 이름):  # 이름[Y] = 관 차례의 이름표
        합 = 겨울 = 칸 = 있음 = 하나 = 0
        for Y in 철들:
            d, 겨 = 자[Y]
            q = defaultdict(list)
            for b, l in zip(d.values(), 이름[Y]):
                q[l].append(b)
            for v in q.values():
                if len(v) < 2:
                    하나 += 1; continue
                x = v[0]
                for b in v[1:]:
                    x &= b
                칸 += 1; 합 += x.bit_count(); 겨울 += (x & 겨).bit_count(); 있음 += x > 0
        return 합, 겨울, 칸, 있음, 하나

    def 같은짝(짝, 이름):
        s = n = 0
        for Y in 철들:
            l = 이름[Y]
            for i, j, v in 짝[Y]:
                if l[i] == l[j]:
                    s += v; n += 1
        return s / n, n

    def 섞(자, 짝, 이름, 안=None):
        rng = random.Random(66); A = []; B = []; C = []
        for _ in range(1000):
            새 = {}
            for Y in 철들:
                관 = list(자[Y][0])
                if 안 is None:
                    l = list(이름[Y]); rng.shuffle(l)
                else:
                    l = [None] * len(관)
                    for u in sorted(set(안[Y])):
                        ix = [i for i, z in enumerate(안[Y]) if z == u]
                        t = [이름[Y][i] for i in ix]; rng.shuffle(t)
                        for i, z in zip(ix, t):
                            l[i] = z
                새[Y] = l
            m = 모두(자, 새)
            A.append(m[0]); C.append(m[3]); B.append(같은짝(짝, 새)[0])
        f = lambda v: (round(sum(v) / 1000, 3), round(sorted(v)[24], 3), round(sorted(v)[974], 3), "최대", round(max(v), 3))
        return dict(합=f(A), 칸=f(C), 짝=f(B))

    for L in (14, 21, 30):
        자 = 끊김(L)
        G = {Y: [구[g] for g in 자[Y][0]] for Y in 철들}
        I = {Y: [기[g] for g in 자[Y][0]] for Y in 철들}
        짝 = {Y: [(i, j, (a & b).bit_count()) for (i, a), (j, b) in itertools.combinations(enumerate(자[Y][0].values()), 2)] for Y in 철들}
        print(f"\n== L={L} 대상 관×철", sum(len(자[Y][0]) for Y in 철들))
        print("구군   (합,겨울,칸,있음,1관뿐)", 모두(자, G), "짝평균", 같은짝(짝, G))
        r = 모두(자, I)
        print("기관   ", r, "겨울몫 %.3f" % (100 * r[1] / r[0]), "짝평균", 같은짝(짝, I))
        q = defaultdict(list); 몫 = defaultdict(list)
        for Y in 철들:
            b = list(자[Y][0].values())
            for i, j, v in 짝[Y]:
                k = ("같은기관" if I[Y][i] == I[Y][j] else "다른기관") + ("같은구" if G[Y][i] == G[Y][j] else "다른구")
                q[k].append(v)
                lo = min(b[i].bit_count(), b[j].bit_count())
                if lo:
                    몫[k].append(v / lo)
        for k in sorted(q):
            print("  ", k, len(q[k]), round(np.mean(q[k]), 3), "겹친 몫", round(100 * np.mean(몫[k]), 2))
        if L == 14:
            e = [b.bit_count() for Y in 철들 for g, b in 자[Y][0].items() if 기[g] == "교육청"]
            o = [b.bit_count() for Y in 철들 for g, b in 자[Y][0].items() if 기[g] != "교육청"]
            print("  끊긴 날 교육청/그 밖", np.mean(e), np.mean(o))
        print("섞기 구군 ", 섞(자, 짝, G))
        print("섞기ㄱ 기관", 섞(자, 짝, I))
        print("섞기ㄴ 기관", 섞(자, 짝, I, G))
        if L == 14:
            비짝 = {}
            for Y in 철들:
                b = [x.bit_count() for x in 자[Y][0].values()]
                비짝[Y] = [(i, j, v / min(b[i], b[j])) for i, j, v in 짝[Y] if min(b[i], b[j])]
            print("겹친 몫: 본", 같은짝(비짝, I), "ㄱ", 섞(자, 비짝, I)["짝"], "ㄴ", 섞(자, 비짝, I, G)["짝"])
            c = Counter()
            for Y in 철들:
                for i, j, v in 짝[Y]:
                    if I[Y][i] == I[Y][j]:
                        c[(I[Y][i] == "교육청", G[Y][i] == G[Y][j])] += 1
            print("같은 기관 짝 (교육청인가, 같은 구인가)", dict(c))


# ---- P066 정의_1721 2절에 실린 열쇠 코드(그 글이 "이 코드가 규칙"이라 함)를 글에서 읽어 쓴다
def p72():
    글 = open(LAB + "/P066/정의_1721_연구원_P066.md", encoding="utf-8").read()
    ns = {}
    exec(re.search(r"```python\n(.*?)```", 글, re.S).group(1), ns)
    서, 출, 취소 = (lambda s: ns["서명열쇠"](s)[1]), (lambda s: ns["출판열쇠"](s)[1]), ns["취소"]
    관 = [("3049536", "북부"), ("15061735", "두류"), ("15073975", "달성"), ("15005090", "수성"), ("15074536", "남부"), ("15073852", "동부"), ("3049525", "서부")]
    권 = re.compile(r"\.\s*(?:제|v\.?|vol\.?|part\.?)?\s*(\d{1,3}|[상중하])\s*(?:권)?\s*(?:[,:].*)?$", re.I)

    def 다듬(s):
        m = 권.search(s); v = ""
        if m:
            v = m.group(1); s = s[:m.start()]
        i = s.find("=")
        if i >= 0:
            j = s.find(" : ", i)
            s = s[:i] + (s[j:] if j >= 0 else "")
        return s, (v.lstrip("0") or "0") if v.isdigit() else v

    def 조각(s):
        t = "".join(c for c in unicodedata.normalize("NFKC", html.unescape(s)).lower() if c.isalnum())
        return frozenset(t[i:i + 2] for i in range(len(t) - 1))

    def 저자(s):
        t = re.split(r"[;,/·]", unicodedata.normalize("NFKC", s).lower())[0]
        t = re.sub(r"\([^)]*\)|\[[^\]]*\]|\{[^}]*\}", "", t)
        t = re.sub("지은이|글쓴이|저자|원작|지음|글|저|그림|엮음|편|:", "", t)
        t = "".join(c for c in t if c.isalnum())
        return t if len(t) >= 2 else ""

    신 = defaultdict(list)
    for r in 읽기(CF + "15089207/latest.csv.gz"):
        if r["서명"].strip() and not 취소.search(r["서명"]):
            신[r["도서관명"]].append(r)
    전체 = 이은 = 0; 모 = []; 후 = []
    for no, nm in 관:
        q = 신["대구광역시립%s도서관" % nm]
        열 = {(서(r["서명"]), 출(r["출판사"])) for r in q}
        저 = defaultdict(set)
        for r in q:
            a = 저자(r["저자"])
            if a:
                저[a].add(조각(r["서명"]))
        줄 = [r for r in 읽기(CF + no + "/latest.csv.gz") if r["서명"].strip() and not re.search("녹화자료|녹음자료|전자자료", r["서명"])]
        전체 += len(줄)
        for r in sorted(줄, key=lambda r: r["등록번호"]):
            t, v = 다듬(r["서명"])
            k = 서(t)
            if v and not k.endswith(v):
                k += v
            if (k, 출(r["발행자"])) in 열:
                이은 += 1; continue
            모.append(r)
            A = [조각(r["서명"]), 조각(t)]
            if any(a and b and len(a & b) / min(len(a), len(b)) >= .8 for b in 저.get(저자(r["저자"]), ()) for a in A):
                후.append(f"{no}:{r['등록번호']}")
    M = len(후)
    print("신착", 전체, "이음", 이은, "모집단", len(모), "후보", M)
    자리 = [int((i + .5) * M / 50) for i in range(50)]
    지 = [후[i] for i in 자리]
    print("자리", 자리[:3], 자리[-1], "지문", hashlib.sha256("\n".join(지).encode()).hexdigest()[:16])
    from scipy.stats import beta
    lo, hi = beta.ppf(.025, 22, 29), beta.ppf(.975, 23, 28)
    f = lambda p: round(100 * (이은 + M * p) / 전체, 3)
    print("셈만(22/50 을 받아들이면)", round(100 * 이은 / 전체, 3), f(.44), f(lo), f(hi), "못정함4 더함", f(.52), "모두", f(1))


def p74():
    메 = sorted(glob.glob(CF + "*/meta.json")); n = 0; 빈 = 0; 빈도서 = 0; 꼴 = Counter()
    가 = re.compile("서명|도서명|책제목|책이름|자료명|표제|ISBN|청구기호|도서제목|국제표준")
    나 = re.compile("도서|책|장서|자료실|서지|문고")
    끝 = re.compile("(일|일자|일시|날|날짜|년월|월)$"); 뺌 = re.compile("기준|대출|반납|예약|상영|대여|생년|휴관|요일")
    for p in 메:
        m = json.load(open(p, encoding="utf-8"))
        칸 = m.get("남긴 칸") or []
        꼴[type(칸).__name__] += 1
        if isinstance(칸, str):
            칸 = 칸.split(",")
        칸 = [re.sub(r"\s", "", str(c)) for c in 칸]
        제 = str(m.get("자료") or "")
        if not 칸:
            빈 += 1; 빈도서 += bool(나.search(제))
        if (any(가.search(c) for c in 칸) or 나.search(제)) and any(끝.search(c) and not 뺌.search(c) for c in 칸):
            n += 1
    print("meta", len(메), "거름1", n, "칸 빈 것", 빈, "그 가운데 도서 쪽 제목", 빈도서, dict(꼴))

    def 날(s):
        try:
            return date.fromisoformat(s.strip()) if re.fullmatch(r"\d{4}-\d\d-\d\d", s.strip()) else None
        except ValueError:
            return None

    def 비(c, Y, m=12):
        일 = [(date(Y + (k == 12), k % 12 + 1, 1) - date(Y, k, 1)).days for k in range(1, 13)]
        h = [c[k] / 일[k] for k in range(12)]
        d = np.median(h[1:11])
        return h[m - 1] / d if d else None

    R = 읽기(CF + "15037752/latest.csv.gz")
    for 칸 in ("자관입력일", "마크생성일"):
        u = defaultdict(lambda: np.zeros(12)); 온 = []
        for r in R:
            d = 날(r[칸])
            if d:
                온.append(d)
                if d.year == 2025:
                    u[r["소장처"]][d.month - 1] += 1
        공 = [v for k, v in sorted(u.items()) if k.startswith("이천시립") and v.sum() >= 200]
        P = np.array([v / v.sum() for v in 공])
        b = [비(v, 2025) for v in 공]; bb = [x for x in b if x is not None]
        통 = [m + 1 for m in range(12) if np.median(P[:, m]) < 1 / 12 and (P[:, m] < 1 / 12).sum() >= len(P) * 2 / 3 - 1e-9]
        print("이천", 칸, min(온), max(온), "줄", len(R), "공공관", len(공), "1월 가운데 %.3f" % (100 * np.median(P[:, 0])), "미만", (P[:, 0] < 1 / 12).sum(),
              "12월비 가운데", np.median(bb), "낼 수 있는", len(bb), "0.5미만", sum(x < .5 for x in bb), "통과 달", 통)
    for 이름, no, 칸, 거 in (("국가유산청", "15088665", "등록일", None), ("안산", "15042117", "등록일자", "도서")):
        ds = [날(r[칸]) for r in 읽기(CF + no + "/latest.csv.gz") if 거 is None or r["도서타입"].strip() == 거]
        ds = [d for d in ds if d]
        해 = defaultdict(list)
        for d in ds:
            해[d.year].append(d)
        대 = [Y for Y in sorted(해) if len(해[Y]) >= 200 and len(set(해[Y])) >= 24 and Y not in (min(ds).year, max(ds).year)]
        P = np.array([[sum(d.month == m for d in 해[Y]) / len(해[Y]) for m in range(1, 13)] for Y in 대])
        짝 = [i for i in range(len(대) - 1) if 대[i + 1] == 대[i] + 1]

        def 값(P):
            Z = P - P.mean(1, keepdims=True); Z /= np.sqrt((Z**2).sum(1, keepdims=True))
            T = [set(np.argsort(-p, kind="stable")[:2]) for p in P]
            return np.median([Z[i] @ Z[i + 1] for i in 짝]), sum(bool(T[i] & T[i + 1]) for i in 짝)
        본 = 값(P); rng = np.random.default_rng(74); a = b = 0
        for _ in range(9999):
            v = 값(np.array([p[rng.permutation(12)] for p in P]))
            a += v[0] >= 본[0] - 1e-12; b += v[1] >= 본[1]
        print(이름, min(ds), max(ds), "대상 해", len(대), 대[0], 대[-1], "1월 미만", (P[:, 0] < 1 / 12).sum(), "짝", len(짝), "상관 %.4f p %.4f" % (본[0], (a + 1) / 1e4), "겹침", 본[1], "p %.4f" % ((b + 1) / 1e4))


for k in sys.argv[1:] or ["66", "72", "74"]:
    {"66": p66, "72": p72, "74": p74}[k]()
