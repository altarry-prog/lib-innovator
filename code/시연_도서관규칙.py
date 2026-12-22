"""도서관 규칙 답하기 — 자치법규 본문에서 여섯 물음의 값과 근거 조를 찾는다.
쓰는 법: 시연_도서관규칙.py 표본|연습|시험|도시 <광역> <기초>   (환경변수 ORD = data/ordinance 폴더)
시험 규칙은 출품/시연/도서관-규칙-답하기/시험.md. 숫자를 지어내지 않고, 못 찾으면 "조문에 없음".
"""
import csv, json, os, random, re, sys

ORD = os.environ.get("ORD", "/home/claude/data/gov-lib-data/data/ordinance")
빼는말 = re.compile("작은도서관|학교도서관|위원회|기금|장애|점자|등록")
물음 = {"Q1": "누가 빌릴 수 있나", "Q2": "한 번에 몇 권", "Q3": "며칠 동안", "Q4": "늘릴 수 있나",
       "Q5": "늦게 돌려주면", "Q6": "잃어버리거나 망가뜨리면"}
없음 = {"값": "조문에 없음", "문서": "", "조": ""}


def 문서들():
    나 = {}
    for r in csv.DictReader(open(f"{ORD}/index.csv", encoding="utf-8-sig")):
        이름 = r["자치법규명"]
        if r["기초"].startswith("_") or not r["기초"] or "도서관" not in 이름 or 빼는말.search(이름):
            continue
        p = f"{ORD}/text/{r['경로']}.md"
        글 = open(p, encoding="utf-8").read()
        나.setdefault((r["광역"], r["기초"]), []).append({"이름": 이름, "경로": p, "글": 글, "시행": r["시행일자"]})
    for v in 나.values():
        v.sort(key=lambda d: d["이름"])
    return 나


def 표본(나):
    틀 = sorted(k for k, v in 나.items() if k != ("경기도", "부천시") and any("대출" in d["글"] for d in v))
    s = random.Random(92).sample(틀, 32)
    return 틀, s[:12], s[12:]


def 조들(d):
    몸 = d["글"].split("\n---\n", 1)[-1]
    쪽 = re.split(r"(?m)^#{2,6}\s*(제\d+조(?:의\d+)?)\s*(.*)$", 몸)
    for i in range(1, len(쪽) - 2, 3):
        글 = re.sub(r"[<\[][^<>\[\]]*(개정|신설|삭제|이동|제목|전문|본조)[^<>\[\]]*[>\]]", "", 쪽[i + 2])
        yield 쪽[i], 쪽[i + 1].strip(" ()"), 글


def 바닥선(docs):
    낱말 = {"Q1": "회원", "Q2": "대출", "Q3": "대출", "Q4": "연장", "Q5": "연체", "Q6": "변상"}
    답 = {}
    for q, w in 낱말.items():
        답[q] = dict(없음)
        for d in docs:
            hit = next(((n, g) for n, t, g in 조들(d) if w in t + g), None)
            if not hit:
                continue
            값 = "있음"
            if q in ("Q2", "Q3"):
                m = re.search(r"(\d+)\s*(?:권|책|점)" if q == "Q2" else r"(\d+)\s*일", hit[1])
                값 = m.group(1) if m else None
            if 값:
                답[q] = {"값": 값, "문서": d["이름"], "조": hit[0]}
            break
    return 답


# ---- 해법 첫 판: 조 고르기(점수) + 값 뽑기. 연습 12곳만 보고 고쳤다 ----
남의것 = re.compile("장난감|공구|영어도서관|어린이영어")
특별 = re.compile("단체|기관|가족|전자책|전자자료|어린이집|장애|순회|상호대차|비도서|시청각|DVD|디브이디|우수|다자녀|임산부|작은도서관|특별")


def 줄들(g):
    return [x.strip() for x in g.split("\n") if x.strip()]


def 뽑기(q, t, g):
    """(점수, 값, 그 줄) 또는 None. 점수가 가장 높은 조를 답으로 낸다."""
    L = 줄들(g)
    if q == "Q1":
        if not re.search("회원|대출", t + g) or re.search("위원|사용료|수강", t):
            return None
        조건 = [x for x in L if re.search(r"주민등록|주소|거주|재직|재학|직장|주민|시민|군민|구민", x)]
        자격 = [x for x in 조건 if re.search("사람|자$|자로|자격|한정|한한|누구|대상|회원증 발급을", x) and not re.search("등본|증명서|신분증|서류|상실|이전하|이동|변경|그만|탈퇴|전출|취소|말소", x)]
        if not 자격:
            return None
        s = 2 + 3 * bool(re.search("자격|대상", t)) + 2 * bool(re.search("회원|대출", t)) + min(len(자격), 3)
        s -= 5 * bool(re.search("상실|취소|탈퇴|정지|제한", t))
        s += 2 * bool(re.search("대출할 수 있|회원.{0,12}자격|가입할 수 있|대출.{0,12}(대상|자격)", g))
        return s, "있음", 자격[0]
    if q in ("Q2", "Q3"):
        식 = r"(\d+)\s*(?:권|책|점)" if q == "Q2" else r"(\d+)\s*일"
        best = None
        for x in L:
            for y in re.split(r"(?<=다)\.\s*|다만,|(?<=하[며고]),|(?<=이며),", x):
                if "대출" not in y + t or re.search("연체|정지|재대출|다시 대출|경과|예약|기증|분실|훼손|변상|요청일", y):
                    continue
                if q == "Q3" and (not re.search("기간|이내|동안|까지", y) or re.search("연장", y) and not re.search("대출기간은|대출 기간은", y)):
                    continue
                if q == "Q3":
                    y2 = re.sub(r"\d+\s*일(?:간|을|의|까지|\s|이내|범위|에서|로)*\s*(?:한\s*번|1회)?[^.]{0,8}연장", "", y)
                else:
                    y2 = y
                m = re.search(식, y2)
                if not m:
                    continue
                s = 5 + 2 * ("대출" in t) + 2 * bool(re.search("1인|1명|한 사람|1회|개인", y)) + 2 * bool(re.search("이내|기간", y)) - 5 * bool(특별.search(y))
                if best is None or s > best[0]:
                    best = (s, m.group(1), x)
        return best if best and best[0] >= 5 else None
    if q == "Q4":
        for x in L:
            if re.search("연장|연기", x) and re.search("대출", t + x) and not re.search("이용시간|개관|운영시간|열람시간|위탁|사용허가|기일을 연장", x):
                m = re.search(r"(\d+)\s*일[^.\d]{0,20}(?:연장|연기)", x) or re.search(r"(?:연장|연기)[^.]{0,25}?(\d+)\s*일", x)
                return 5 + 2 * ("대출" in t) + 2 * bool(m), (m.group(1) if m else "있음(날 수 없음)"), x
        return None
    if q == "Q5":
        for x in L:
            if re.search("연체|지연|기한.{0,12}(경과|넘|내에 반납하지|까지 반납하지)|반납.{0,14}(하지 (?:않|아니)|게을리|어긴|경과|지체)|반환.{0,14}(하지|않|게을리|지체)|미반납", x):
                둘레 = x + g
                if re.search("대출.{0,25}(정지|제한|중지|거부|금지|할 수 없|하지 아니)|정지|이용.{0,10}제한", 둘레):
                    s = 4 + 3 * bool(re.search("정지|제한|거부|제재|중지", t)) + 3 * bool(re.search("정지|제한|거부|제재|중지|할 수 없", x)) + ("대출" in 둘레)
                    s -= 4 * bool(re.search("자격.{0,4}(상실|취소)", t))
                    return s, "있음", x
        return None
    if q == "Q6":
        for x in L:
            if re.search("변상|배상|보상", x) and re.search("분실|훼손|망실|멸실|파손|오손|잃", g):
                s = 4 + 3 * bool(re.search("자료|도서|책", x)) + 2 * bool(re.search("변상|분실|훼손|망실", t)) - 5 * bool(re.search("위탁|기증|기탁|사용허가|수당|시설", t))
                s -= 4 * bool(re.search("변상.{0,8}(하지|않|아니|의무)", x)) + 3 * bool(re.search("상실|취소|제한|거부|정지", t))
                return s, "있음", x
        return None


def 해법(docs):
    답 = {}
    for q in 물음:
        후보 = []
        for i, d in enumerate(docs):
            if 남의것.search(d["이름"]):
                continue
            for n, t, g in 조들(d):
                if re.match("삭제", t):
                    continue
                r = 뽑기(q, t, g)
                if r:
                    후보.append((r[0], -i, r[1], d["이름"], n, r[2]))
        if 후보:
            s, _, 값, 이름, n, 글 = max(후보, key=lambda c: c[:2])
            답[q] = {"값": 값, "문서": 이름, "조": n, "근거글": 글[:160]}
        else:
            답[q] = dict(없음)
    return 답


if __name__ == "__main__":
    나 = 문서들()
    틀, 연습, 시험 = 표본(나)
    일 = sys.argv[1]
    if 일 == "표본":
        print(json.dumps({"시군구": len(나), "틀": len(틀), "연습": 연습, "시험": 시험}, ensure_ascii=False, indent=1))
    else:
        곳 = {"연습": 연습, "시험": 시험}.get(일) or [tuple(sys.argv[2:4])]
        print(json.dumps([{"광역": k[0], "기초": k[1], "해법": 해법(나[k]), "바닥선ㄱ": 바닥선(나[k])} for k in 곳], ensure_ascii=False, indent=1))
