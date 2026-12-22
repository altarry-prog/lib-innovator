"""도서관 규칙 답하기 — 자치법규 본문에서 여섯 물음의 값과 근거 조를 찾는다.
쓰는 법: 시연_도서관규칙.py 표본|연습|시험|둘째|도시 <광역> <기초>   (환경변수 ORD = data/ordinance 폴더)
시험 규칙은 출품/시연/도서관-규칙-답하기/시험.md. 숫자를 지어내지 않고, 못 찾으면 "조문에 없음".
둘째 판(2026-12-23 01시대): 첫 시험에서 틀린 꼴을 첫 시험·연습 도시와 부천만 보고 고쳤다. 첫 판은 커밋 56ae6d8.
"""
import csv, json, os, random, re, sys

ORD = os.environ.get("ORD", "/home/claude/data/gov-lib-data/data/ordinance")
빼는말 = re.compile("작은도서관|학교도서관|위원회|기금|장애|점자|등록")
물음 = {"Q1": "누가 빌릴 수 있나", "Q2": "한 번에 몇 권", "Q3": "며칠 동안", "Q4": "늘릴 수 있나",
       "Q5": "늦게 돌려주면", "Q6": "잃어버리거나 망가뜨리면"}
없음 = {"값": "조문에 없음", "문서": "", "조": ""}


한이름 = {"전라남도": "전남광주통합특별시", "광주광역시": "전남광주통합특별시"}


def 문서들(합침=False):
    """합침=True 면 광역 이름이 둘인 시군구를 하나로 묶는다(시험.md 6절)."""
    나 = {}
    for r in csv.DictReader(open(f"{ORD}/index.csv", encoding="utf-8-sig")):
        이름 = r["자치법규명"]
        if r["기초"].startswith("_") or not r["기초"] or "도서관" not in 이름 or 빼는말.search(이름):
            continue
        p = f"{ORD}/text/{r['경로']}.md"
        글 = open(p, encoding="utf-8").read()
        나.setdefault((한이름.get(r["광역"], r["광역"]) if 합침 else r["광역"], r["기초"]), []).append({"이름": 이름, "경로": p, "글": 글, "시행": r["시행일자"]})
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


# ---- 해법: 조 고르기(점수) + 값 뽑기 ----
남의것 = re.compile(r"장난감|공구|영어도서관|어린이영어|작은\s*도서관|제적")
딴도서관 = re.compile("어린이|기적의|학교마을|상생협력")  # 시군구의 대표 도서관이 아닌 곳은 뒤로
특별 = re.compile("단체|기관|가족|전자책|전자자료|어린이집|장애|순회|상호대차|비도서|시청각|DVD|디브이디|우수|다자녀|임산부|작은도서관|특별")


def 줄들(g):
    return [x.strip() for x in g.split("\n") if x.strip()]


def 날수로(x):
    """1주일·2주·일주일을 날 수로 바꾼다(값을 뽑을 때만, 보여 주는 글은 원문)."""
    x = re.sub(r"일주일", "7일", x)
    return re.sub(r"(\d+)\s*주(?:일|간)?(?![년차택민소])", lambda m: f"{int(m.group(1)) * 7}일", x)


def 이은줄(L):
    """호(1. 2.)로 나눈 줄 앞에 그 항의 첫머리를 붙인다: (원문 줄, 항 첫머리)."""
    머리 = ""
    for x in L:
        if re.match(r"\d+\.", x):
            yield x, 머리
        else:
            머리 = re.split(r"다\.", x)[0]
            yield x, ""


def 기본기간(t, g):
    r = 뽑기("Q3", t, g)
    return int(r[1]) if r else None


def 뽑기(q, t, g):
    """(점수, 값, 그 줄) 또는 None. 점수가 가장 높은 조를 답으로 낸다."""
    L = 줄들(g)
    if q == "Q1":
        if not re.search("회원|대출", t + g) or re.search("위원|사용료|수강", t):
            return None
        조건 = [x for x in L if re.search(r"주민등록|주소|거주|재직|재학|직장|주민|시민|군민|구민|도민|국민|외국인등록", x)]
        자격 = [x for x in 조건 if re.search("사람|자$|자로|자격|한정|한한|누구|대상|회원증 발급을|[도시군구]민에게", x) and not re.search("상실|이전하|이동|변경|그만|탈퇴|전출|취소|말소", x)
              and (not re.search("등본|증명서|신분증|서류", x) or re.search(r"(신고를 한|되어 ?있는|거주하는|둔|재직|재학)[^:]{0,12}(사람|자|생)\)?\s*:", x))]
        if not 자격:
            return None
        s = 2 + 3 * bool(re.search("자격|대상", t)) + 2 * bool(re.search("회원|대출", t)) + min(len(자격), 3)
        s -= 5 * bool(re.search("상실|취소|탈퇴|정지|제한", t))
        s += 2 * bool(re.search("대출할 수 있|회원.{0,12}자격|가입할 수 있|대출.{0,12}(대상|자격)", g))
        return s, "있음", 자격[0]
    if q in ("Q2", "Q3"):
        식 = r"(\d+)\s*(?:권|책|점)" if q == "Q2" else r"(\d+)\s*일"
        best = None
        for x, 머리 in 이은줄(L):
            for y in re.split(r"(?<=다)\.\s*|다만,?|(?<=하[며고되]),|(?<=이며),|(?<=이내)\.\s*", 날수로(x)):
                if 머리 and q == "Q3" and not re.search("기간|기한|기일", 머리) or 머리 and q == "Q2" and re.search("기간|기한", 머리) and not re.search("권|수", 머리):
                    continue
                if "대출" not in y + t + 머리 or re.search("연체|정지|재대출|다시 대출|경과|예약|기증|분실|훼손|변상|요청일", y):
                    continue
                if q == "Q3" and (not re.search("기간|기한|이내|동안|까지|부터", y) or re.search("연장", y) and not re.search("(대출|반납) ?(기간|기한)은|대출일 ?(부터|로부터)", y)):
                    continue
                if q == "Q3":
                    y2 = re.sub(r"\d+\s*일(?:간|을|의|까지|\s|이내|범위|에서|로)*\s*(?:한\s*번|1회)?[^.]{0,8}연장", "", y)
                else:
                    y2 = y
                m = re.search(식, y2)
                if not m:
                    continue
                s = 5 + 2 * ("대출" in t) + 2 * bool(re.search("1인|1명|한 사람|1회|개인", y)) + 2 * bool(re.search("이내|기간", y)) - 5 * bool(특별.search(y) and not re.search("개인 ?회원|개인은|개인 ?:", y))
                if best is None or s > best[0]:
                    best = (s, m.group(1), x)
        return best if best and best[0] >= 5 else None
    if q == "Q4":
        best = None
        for x0, 머리 in 이은줄(L):
            x = 날수로(x0)
            if re.search("연장|연기", x) and re.search("대출", t + x + 머리 + ("대출" if re.search("연장|연기", t) and "대출" in g else "")) and not re.search("이용시간|개관|운영시간|열람시간|위탁|사용허가|기일을 연장", x):
                모두 = re.search(r"(?:연장 ?(?:기간|일수)?을? ?포함|총 ?(?:대출)? ?기간)[^.]{0,30}?(\d+)\s*일", x)
                if 모두:  # "연장기간을 포함하여 21일" → 늘리는 날은 기본 기간을 뺀 수
                    밑 = 기본기간(t, g)
                    값 = str(int(모두.group(1)) - 밑) if 밑 and int(모두.group(1)) > 밑 else None
                else:
                    m = re.search(r"(\d+)\s*일[^.\d]{0,20}(?:연장|연기)", x) or re.search(r"(?:연장|연기)[^.]{0,25}?(\d+)\s*일(?! ?전)", x)
                    값 = m.group(1) if m else None
                s = 5 + 2 * ("대출" in t) + 2 * bool(값) - 3 * bool(특별.search(x) and not re.search("개인", x))
                if best is None or s > best[0]:
                    best = (s, 값 or "있음(날 수 없음)", x0)
        return best
    if q == "Q5":
        for x in L:
            if re.search("연체|지연|기한.{0,12}(경과|넘|내에 반납하지|까지 반납하지)|반납.{0,14}(하지 (?:않|아니)|게을리|어긴|경과|지체)|반환.{0,14}(하지|않|게을리|지체)|미반납|(기한|기일|기간)[을를]? ?초과", x):
                둘레 = x + g
                if re.search("대출.{0,25}(정지|제한|중지|거부|금지|할 수 없|하지 아니)|정지|(이용|대출).{0,10}제한", 둘레):
                    s = 4 + 3 * bool(re.search("정지|제한|거부|제재|중지", t)) + 3 * bool(re.search("정지|제한|거부|제재|중지|할 수 없", x)) + ("대출" in 둘레)
                    s += 2 * bool(re.search(r"연체.{0,6}(일|날|기간).{0,4}만큼|초과.{0,3}일.{0,4}만큼|연체한 일수", 둘레))  # 얼마나 막히는지 적은 조를 앞에
                    s -= 4 * bool(re.search("자격.{0,4}(상실|취소)", t) and not re.search("정지|제한", t))
                    return s, "있음", x
        return None
    if q == "Q6":
        for x in L:
            if re.search("변상|배상|보상", x) and (re.search("분실|훼손|망실|멸실|파손|오손|잃", g) or re.search("변상", t) and "실비" not in t):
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
                    후보.append((r[0] - 4 * bool(딴도서관.search(d["이름"])), -i, r[1], d["이름"], n, r[2]))
        if 후보:
            s, _, 값, 이름, n, 글 = max(후보, key=lambda c: c[:2])
            답[q] = {"값": 값, "문서": 이름, "조": n, "근거글": 글[:160]}
        else:
            답[q] = dict(없음)
    return 답


def 본문없는것(docs):
    """조가 하나도 없는 문서(본문이 첨부파일뿐). 이때 "조문에 없음"은 규칙이 없다는 뜻이 아니다."""
    return [d["이름"] for d in docs if not 남의것.search(d["이름"]) and not list(조들(d))]


if __name__ == "__main__":
    일 = sys.argv[1]
    나 = 문서들()
    틀, 연습, 시험 = 표본(나)
    if 일 in ("둘째", "도시"):
        나 = 문서들(합침=True)
        표 = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../출품/시연/도서관-규칙-답하기/채점/둘째/표본.csv")
        둘째 = list(dict.fromkeys((r["광역(합친 이름)"], r["기초"]) for r in csv.DictReader(open(표, encoding="utf-8-sig"))))
    if 일 == "표본":
        print(json.dumps({"시군구": len(나), "틀": len(틀), "연습": 연습, "시험": 시험}, ensure_ascii=False, indent=1))
    else:
        곳 = 둘째 if 일 == "둘째" else {"연습": 연습, "시험": 시험}.get(일) or [(한이름.get(sys.argv[2], sys.argv[2]), sys.argv[3])]
        print(json.dumps([{"광역": k[0], "기초": k[1], "해법": 해법(나[k]), "바닥선ㄱ": 바닥선(나[k]), "원천에 본문 없는 문서": 본문없는것(나[k])} for k in 곳], ensure_ascii=False, indent=1))
