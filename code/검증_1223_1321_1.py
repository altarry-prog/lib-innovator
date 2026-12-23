#!/usr/bin/env python3
"""검증원-1 (2026-12-23 13:21) C132-01~03 재계산. 주장 문장의 정의만 보고 새로 씀.
쓰는 법: python3 -I code/검증_1223_1321_1.py <latest.csv.gz 여섯 개를 <번호>.csv.gz 로 둔 폴더>
문장이 덜 정한 곳은 갈래(변형)로 둘 다 잰다. 첫 갈래가 결과를 보기 전에 정한 읽기."""
import csv, gzip, io, itertools, math, re, sys
from collections import Counter, defaultdict

D = sys.argv[1]
IDS = ["3075601", "15099803", "15048864", "15005090", "15061735", "3049536"]
CALL = re.compile(r"(?<![\d.])(\d{3})(?:\.\d+)*-")
YEAR = re.compile(r"(?:19|20)\d\d")
ROLES = sorted("지음 지은이 저 저자 글 그림 글그림 글·그림 그림·글 글.그림 글/그림 지음·그림 쓰고그림 쓰고 그린이 글쓴이 "
               "엮음 엮은이 편 편저 편집 엮고씀 씀 옮김 역 번역 원작 원저 감수 공저 공지음 기획 만화 만듦 사진 저술 외 펴냄 "
               "구성 각색 각본 극본 감독 작 편역 해설 채록 시 외지음 [공]지음 공편 공편저 공역 지도 강의 말 연구 집필 작가".split(),
               key=len, reverse=True)


def rows():
    n = 0
    for i in IDS:
        with gzip.open(f"{D}/{i}.csv.gz", "rt", encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                n += 1
                yield (i, n, r["서명"] or "", r["저자"] or "", r.get("발행자") or r.get("출판사") or "",
                       r.get("발행년") or r.get("출판연도") or "", r["청구기호"] or "")


def name_vol(t, dot, whole):
    t = re.sub(r"\[[^\]]*\]", "", t)
    p = re.compile(r"\. (\d+)" if dot == "strict" else r"\.\s*(\d+)")
    m0 = p.search(t)
    s = t.split("=")[0].split(" : ")[0]
    m = p.search(s)
    if m:
        s = s[:m.start()]
    v = (m0 if whole else m)
    s = re.sub(r"^\s*\([^)]*\)", "", s)
    return "".join(c for c in s if c.isalnum()).lower(), v.group(1) if v else ""


def author(a, mode):
    a = re.sub(r"\([^)]*\)|\[[^\]]*\]", " ", a)
    a = re.split(r"[;,:]", a)[0].strip()
    if mode != "없음":
        go = True
        while go:
            go = False
            for w in ROLES if mode == "넓게" else ("지음", "글", "그림", "엮음", "글·그림"):
                if a.endswith(" " + w):
                    a = a[: -len(w)].strip(" ·.")
                    go = True
                    break
    return re.sub(r"\s", "", a)


def pubn(p):
    p = re.sub(r"\([^)]*\)|\[[^\]]*\]", "", p).replace("주식회사", "")
    return "".join(c for c in p if c.isalnum())


def top(c):
    return min(c.items(), key=lambda x: (-x[1], x[0]))[0]


RAW = list(rows())
KEEP = []
for i, n, t, a, p, y, c in RAW:
    m, ym = CALL.search(c), YEAR.search(y)
    if m and ym and re.search("[가-힣]", t) and not re.search("DVD|비디오|전자자료|CD", c + t):
        KEEP.append((i, n, t, a, p, int(ym.group()), m.group(1)))


def run(dot, whole, mode, full=False):
    B = []
    for i, n, t, a, p, y, k in KEEP:
        nm, v = name_vol(t, dot, whole)
        B.append(dict(i=i, n=n, t=t, nm=nm, v=v, au=author(a, mode), pb=pubn(p), y=y, k=k))
    # C132-01
    h, o = defaultdict(Counter), defaultdict(Counter)
    for b in B:
        if b["nm"]:
            (h if b["i"] == IDS[0] else o)[(b["nm"], b["v"], b["au"], b["y"])][b["k"]] += 1
    seen, tot, ok = set(), 0, 0
    for k in sorted(set(h) & set(o)):
        if k[0] not in seen:
            seen.add(k[0]); tot += 1; ok += top(h[k]) == top(o[k])
    out = [("C1", tot, ok, round(100 * ok / tot, 1))]
    # C132-02
    train = [b for b in B if b["y"] <= 2024]
    ban = {b["nm"] for b in train} | {b["nm"] for b in B if b["i"] != IDS[0]}
    pick = {}
    for b in sorted((b for b in B if b["i"] == IDS[0] and b["y"] in (2025, 2026) and b["nm"] and b["nm"] not in ban),
                    key=lambda b: (b["nm"], b["v"], b["y"], b["au"], b["k"])):
        pick.setdefault(b["nm"], b)
    T = list(pick.values())
    out.append(("C2", len(T), dict(Counter(b["y"] for b in T))))
    out.append(("익히는 줄", len(train), "서로 다른 묶음", len({b["nm"] for b in train}),
                "묶음+권차+지은이+해", len({(b["nm"], b["v"], b["au"], b["y"]) for b in train})))
    if not full:
        return out
    # C132-03. 익히는 몫을 (줄 그대로 / 묶음마다 한 권) 두 갈래로
    one = {}
    for b in sorted(train, key=lambda b: (b["nm"], b["v"], b["y"], b["au"], b["k"])):
        one.setdefault(b["nm"], b)
    for lab, tr in (("줄", train), ("묶음마다 한 권", sorted(one.values(), key=lambda b: b["n"]))):
        A, P = defaultdict(Counter), defaultdict(Counter)
        for b in tr:
            if b["au"]: A[b["au"]][b["k"]] += 1
            if b["pb"]: P[b["pb"]][b["k"]] += 1
        g = lambda b: top(A[b["au"]]) if b["au"] in A else top(P[b["pb"]]) if b["pb"] in P else "813"
        ra = sum(g(b) == b["k"] for b in T)

        def grams(t):
            s = "".join(c for c in re.sub(r"\[[^\]]*\]", "", t) if c.isalnum()).lower()
            return Counter(s[j:j + 2] for j in range(len(s) - 1))
        G = [grams(b["t"]) for b in tr]
        df = Counter(x for q in G for x in q); N = len(tr)
        idf = lambda x: math.log((N + 1) / (df.get(x, 0) + 1))

        def vec(q):
            w = {x: c * idf(x) for x, c in q.items()}
            L = math.sqrt(sum(x * x for x in w.values())) or 1
            return {x: c / L for x, c in w.items()}
        inv = defaultdict(list)
        for j, q in enumerate(G):
            for x, w in vec(q).items(): inv[x].append((j, w))
        rb = zero = 0
        for b in T:
            s = defaultdict(float)
            for x, w in vec(grams(b["t"])).items():
                for j, u in inv.get(x, ()): s[j] += w * u
            best = sorted(s.items(), key=lambda z: (-round(z[1], 12), z[0]))[:5]
            if not best:
                zero += 1; pred = "813"
            else:
                c = defaultdict(float)
                for j, u in best: c[tr[j]["k"]] += u
                pred = min(c.items(), key=lambda z: (-round(z[1], 12), z[0]))[0]
            rb += pred == b["k"]
        rc = sum(b["k"] == "813" for b in T)
        n = len(T)
        out.append(("C3", lab, N, *(f"{x} ({100*x/n:.1f}%)" for x in (ra, rb, rc)), "겹침 0권:", zero))
    return out


print("온 줄", len(RAW), "고른 줄", len(KEEP), dict(Counter(k[0] for k in KEEP)))
for dot, whole, mode in itertools.product(("strict", "loose"), (True, False), ("넓게", "좁게")):
    print("\n점+숫자", dot, "| 권차 찾는 곳", "서명 전체" if whole else "자른 뒤", "| 역할 말", mode)
    for x in run(dot, whole, mode, full=True): print("  ", *x)

# ---- 어긋난 까닭 찾기(위 결과와 주장 값을 맞대 본 뒤에 더함): 기본 갈래에서 한 곳씩만 바꾼다
print("\n[까닭 찾기] 기본 = strict / 서명 전체 / 넓게, 한 곳씩 바꿈")
_nv, _au = name_vol, author


def nv_with(cls=None, paren_first=False, order="기본", nfkc=False, paren_loop=False):
    import unicodedata
    def f(t, dot, whole):
        if nfkc: t = unicodedata.normalize("NFKC", t)
        t = re.sub(r"\[[^\]]*\]", "", t)
        p = re.compile(r"\. (\d+)")
        m0 = p.search(t)
        s = t
        if paren_first: s = re.sub(r"^\s*\([^)]*\)", "", s)
        s = re.split(r"=", s)[0].split(" : ")[0]
        s = s[:p.search(s).start()] if p.search(s) else s
        if not paren_first: s = re.sub(r"^\s*(\([^)]*\)\s*)+" if paren_loop else r"^\s*\([^)]*\)", "", s)
        s = re.sub(cls, "", s) if cls else "".join(c for c in s if c.isalnum())
        return s.lower(), m0.group(1) if m0 else ""
    return f


def au_with(split=r"[;,:]", glued=False, bracket=True):
    def f(a, mode):
        a = re.sub(r"\([^)]*\)|\[[^\]]*\]" if bracket else r"\([^)]*\)", " ", a)
        a = re.split(split, a)[0].strip()
        for _ in range(4):
            for w in ROLES:
                if len(w) > 1 and a.endswith(w) and (glued or a.endswith(" " + w)) and len(a) > len(w):
                    a = a[: -len(w)].strip(" ·."); break
        return re.sub(r"\s", "", a)
    return f


TRY = {"묶음 글자=한글·영문·숫자만": (nv_with(r"[^0-9A-Za-z가-힣]"), _au),
       "묶음 글자=\\W 와 _ 뺌": (nv_with(r"[\W_]"), _au),
       "앞 괄호를 먼저 뗌": (nv_with(paren_first=True), _au),
       "앞 괄호를 여럿 뗌": (nv_with(paren_loop=True), _au),
       "NFKC": (nv_with(nfkc=True), _au),
       "역할 말이 붙어 있어도 뗌": (_nv, au_with(glued=True)),
       "지은이 [..] 는 둠": (_nv, au_with(bracket=False)),
       "지은이 [..] 둠·붙은 역할 뗌": (_nv, au_with(glued=True, bracket=False))}
for lab, (f, g) in TRY.items():
    name_vol, author = f, g
    print(" *", lab)
    for x in run("strict", True, "넓게", full=True):
        if "묶음마다 한 권" not in x: print("    ", *x)
name_vol, author = _nv, _au
print("빈 묶음 이름인 고른 줄", [(i, t, k) for i, n, t, a, p, y, k in KEEP if not name_vol(t, "strict", True)[0]][:10])
last = Counter(re.split(r"[;,:]", re.sub(r"\([^)]*\)|\[[^\]]*\]", " ", a))[0].strip().split(" ")[-1] for _, _, _, a, *_ in KEEP)
print("첫 지은이 칸 끝말 잦은 것(두 글자 이하는 이름일 수 있어 역할 말만)", [(w, c) for w, c in last.most_common(60) if any(w.endswith(r) for r in ROLES if len(r) > 1) or w in ROLES])

# ---- C132-02 한 권 차이 찾기: 지은이와 상관없는 곳만 바꾼다
print("\n[C132-02 한 권 차이]")
def base_ban(namef, src):
    kn = [(i, n, namef(t), y, k, t) for i, n, t, a, p, y, k in KEEP]
    ban = {x[2] for x in kn if x[3] <= 2024 or x[0] != IDS[0]} | src
    S = {x[2]: x for x in reversed(kn) if x[0] == IDS[0] and x[3] in (2025, 2026) and x[2] and x[2] not in ban}
    return S
def nm(t, eq="=", col=" : ", br=r"\[[^\]]*\]", dot=r"\. \d+", par=r"^\s*\([^)]*\)"):
    t = re.sub(br, "", t)
    for x in (eq, col): t = t.split(x)[0]
    t = re.split(dot, t)[0]
    return "".join(c for c in re.sub(par, "", t) if c.isalnum()).lower()
B0 = base_ban(nm, set())
allr = {nm(t) for i, n, t, a, p, y, c in RAW if i != IDS[0]}
V = {"기본": B0, "다른 목록의 버린 줄까지 막음": base_ban(nm, allr),
     '" = " 앞': base_ban(lambda t: nm(t, eq=" = "), set()), '":" 앞(빈칸 없이)': base_ban(lambda t: nm(t, col=":"), set()),
     "마침표 뒤 빈칸 없어도": base_ban(lambda t: nm(t, dot=r"\.\s*\d+"), set()),
     "숫자 뒤 끝이나 빈칸": base_ban(lambda t: nm(t, dot=r"\. \d+(?=\s|$)"), set()),
     "[..] 를 빈칸으로": base_ban(lambda t: nm(t, br=r"\s*\[.*?\]\s*"), set()),
     "앞 괄호 안 뗌": base_ban(lambda t: nm(t, par=r"^$"), set())}
for lab, S in V.items():
    gone = [(x[3], x[4], x[5][:60]) for k, x in B0.items() if k not in S]
    print(" *", lab, len(S), dict(Counter(x[3] for x in S.values())), "빠진 것:", gone[:3] if len(gone) < 40 else len(gone))
print("한 글자 이름", [(x[3], x[4], x[5]) for k, x in B0.items() if len(k) == 1])
print("DVD/CD 소문자", sum(bool(re.search("dvd|cd", c + t, re.I)) and not re.search("DVD|CD", c + t) for i, n, t, a, p, y, c in RAW if i == IDS[0]))
print("여러 해가 읽히는 줄", [(y, t[:30]) for i, n, t, a, p, y, c in RAW if len(YEAR.findall(y)) > 1 or not re.fullmatch(r"\s*(19|20)\d\d\s*", y or "")][:8])

print("\n[한 권 차이 — 마지막으로 본 것]")
print("지은이 칸이 빈 고른 줄", [(i, y, k, t[:40], a[:20]) for i, n, t, a, p, y, k in KEEP if not author(a, "넓게")][:12])
print("출판사가 빈 고른 줄", sum(not pubn(p) for *_, p, y, k in KEEP))
for lab, f in {'" :" 앞': lambda t: nm(t, col=" :"), '": " 앞': lambda t: nm(t, col=": "),
               "[ 가 안 닫혀도 뗌": lambda t: nm(t, br=r"\[[^\]]*(?:\]|$)"),
               "괄호 모두 뗌": lambda t: nm(re.sub(r"\([^)]*\)", "", t)),
               "숫자 사이 점 소수 뺌": lambda t: nm(t, dot=r"(?<!\d)\. \d+")}.items():
    S = base_ban(f, set())
    print(" *", lab, len(S), "빠진 것", [(x[3], x[4], x[5][:50]) for k, x in B0.items() if k not in S][:3])

print("\n[지은이 칸이 빈 줄을 버리면 / '괄호를 빼고'의 읽기]  (모두 주장 값을 본 뒤에 잰 것)")
ALL = KEEP
def au_v(sym, glued, roles):
    R = sorted(roles, key=len, reverse=True)
    def f(a, mode):
        a = {"안까지": lambda: re.sub(r"\([^)]*\)|\[[^\]]*\]", " ", a),
             "기호만": lambda: re.sub(r"[()\[\]]", "", a),
             "()안·[]기호": lambda: re.sub(r"[\[\]]", "", re.sub(r"\([^)]*\)", " ", a))}[sym]()
        a = re.split(r"[;,:]", a)[0].strip()
        go = True
        while go:
            go = False
            for w in R:
                if a.endswith(w) and len(a) > len(w) and (a.endswith(" " + w) or glued and len(w) > 1):
                    a = a[: -len(w)].strip(" ·./"); go = True; break
        return re.sub(r"\s", "", a)
    return f
SMALL = "지음 글 그림 엮음 글·그림 옮김 저 편".split()
for drop in ("칸이 빔", "안 버림"):
    KEEP = [x for x in ALL if x[3].strip()] if drop == "칸이 빔" else ALL
    print("버리는 줄:", drop, len(ALL) - len(KEEP), "| 그중 2024 이하", sum(x[5] <= 2024 for x in ALL) - sum(x[5] <= 2024 for x in KEEP))
    for sym, glued, (rl, R) in itertools.product(("안까지", "기호만", "()안·[]기호"), (False, True), (("넓은 말", ROLES), ("여덟 말", SMALL))):
        author = au_v(sym, glued, R)
        r = run("strict", True, "넓게", full=True)
        print("  ", sym, "붙은것도" if glued else "빈칸뒤만", rl, "|", *r[0][1:], "|", *r[1][1:], "|", r[2][1], "|", *r[3][3:6])
