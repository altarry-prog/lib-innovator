#!/usr/bin/env python3
"""전국 시군구 공립 도서관 운영 조례·규칙에서 항목별 값을 뽑는다(시험 문항 고르기용 도움 표).

쓰는 법: python3 code/모델준비_조례항목.py <gov-lib-data 경로> [--점검 <씨앗수>]
  만드는 것: 모델준비/도움/조례-항목분포.csv
  --표   : md 에 붙일 분포 표를 화면에 찍는다.
  --보기 <항목> <정규식> : 그 값이 나온 근거 문장을 찍는다(파일은 안 씀).
  --점검 N : 항목마다 10건을 씨앗 N 으로 골라 값과 원문 조각을 찍는다(파일은 안 씀).
같은 원문이면 늘 같은 결과가 나온다. 바깥 연결 없음.
"""
import collections, csv, json, pathlib, random, re, sys

기준일 = "2026-12-23"
여기 = pathlib.Path(__file__).resolve().parent.parent
# 공립 도서관 '운영' 이 아닌 법규를 이름으로 뺀다
뺄이름 = re.compile(r"장난감|작은\s*도서관|기증|사립|이동\s*도서관|교육청|야간\s*복무|재활용|청사\s*도서관|학교\s*마을|사용료")
기초없는곳 = {"세종특별자치시", "제주특별자치도"}  # 본청이 곧 기초 노릇
항목들 = ["위원 임기", "위원 연임", "위원 수(상한)", "정기 휴관일", "대출 책 수", "대출 책 수(통합 한도)",
        "대출 기간", "대출 연장 일수", "연체 대출 정지", "회원 자격", "자료실 평일 시간", "열람실 평일 시간"]


def 씻기(t):
    t = re.sub(r"<[^<>\n]*>|〈[^〈〉\n]*〉|\[[^\[\]\n]*\]|〔[^〔〕\n]*〕", "", t)
    t = re.sub(r"\((?:일부|전문|단서|본조|본항|본호)?\s*(?:개정|신설|삭제)[^()\n]*\)", "", t)
    t = re.sub(r"\((?:\d{4}\.\s*\d+\.\s*\d+\.?[,\s]*(?:개정|신설|조제목개정)*)+\)", "", t)
    return re.sub(r"[ \t\u3000\xa0]+", " ", t)


def 조나누기(t):
    """[(조, 제목, 본문)] — 부칙은 뺀다."""
    t = t.split("---", 2)[2]
    t = re.split(r"\n#+ *부\s*칙|\n\s*부\s{2,}칙", t)[0]
    out = []
    for m in re.finditer(r"^#{3,} *(제\d+조(?:의\d+)?)([^\n]*)\n(.*?)(?=^#|\Z)", t, re.S | re.M):
        out.append((m[1], 씻기(m[2]).strip(" ()"), 씻기(m[3]).strip()))
    return out


def 문장(b):
    """줄과 '다.' 에서 끊는다."""
    return [s.strip() for l in b.split("\n") for s in re.split(r"(?<=다)\.\s*", l) if s.strip()]


# ── 위원회 ──────────────────────────────────────────
def 위원회(조들):
    지금, r = None, {}
    for 조, 제목, b in 조들:
        for m in re.finditer(r"([가-힣ㆍ·]*(?: ?[가-힣ㆍ·]+)? ?위원회) ?[\"”']?\s*(?:\( ?이하|를 (?:둔|두|설치|구성))", b):
            이름 = m[1]
            if re.search(r"심의|선정|수탁|위탁|자문|서점|평가|추진|분과|소위|선정", 이름) and not re.search("운영위|도서관위", 이름):
                지금 = "다른"
            elif re.search(r"운영 ?위원회|도서관 ?위원회|독서[가-힣 ]*위원회", 이름):
                지금 = "운영"
        if 지금 != "운영" or re.search("심의위원회|선정위원회|수탁", b) and "운영위" not in b:
            continue
        ss = 문장(b)
        for i, s in enumerate(ss):
            if "위원 임기" not in r:
                m = re.search(r"임기는[^.]{0,25}?(\d+) ?년", s)
                if m and not re.search(r"보궐위원의 임기는[^.]{0,10}\d", s) and not re.search("위원장[^,.]{0,8}임기", s[:m.start() + 3]):
                    r["위원 임기"] = (m[1] + "년", 조, s)
                    뒤 = s[m.end():] + " " + (ss[i + 1] if i + 1 < len(ss) else "")
                    뒤 = re.sub(r"(다만|단),? ?보궐.*", "", 뒤)
                    if "연임" in 뒤 or "중임" in 뒤:
                        c = re.search(r"(한|두|세|\d+) ?(?:차례|번|회)", 뒤)
                        if re.search("(연임|중임)[^,.]{0,6}(없|못|아니)", 뒤): v = "연임 못 함"
                        elif re.search(r"\d ?회 이상 연임되지", 뒤): v = str(int(c[1]) - 1) + "번까지"
                        elif c: v = {"한": "1", "두": "2", "세": "3"}.get(c[1], c[1]) + "번까지"
                        else: v = "횟수 제한 없이 연임"
                    else: v = "연임 말 없음"
                    r["위원 연임"] = (v, 조, s + " / " + (ss[i + 1] if i + 1 < len(ss) else ""))
            if "위원 수(상한)" not in r and "위원" in s and not re.search("소위원회|분과", s):
                m = re.search(r"(\d+) ?[명인] ?(?:이내|이하)", s)
                if m and re.search("구성|둔다|두며|두고|위원으로|한다", s):
                    r["위원 수(상한)"] = (m[1] + "명 이내", 조, s)
    return r


# ── 휴관일 ──────────────────────────────────────────
요 = "월화수목금토일"
def 휴관(조들):
    for 조, 제목, b in 조들:
        if not re.search("휴관|이용 ?시간|운영 ?시간|개관|이용일", 제목) and not re.search("휴관일은", b): continue
        if "휴관" not in 제목 + b: continue
        값, 근거, 휴관목 = set(), [], "휴관" in 제목 and "시간" not in 제목
        for l in b.split("\n"):
            if re.search("휴관", l): 휴관목 = True
            elif re.search(r"시간은", l): 휴관목 = False
            if not 휴관목 or re.search(r"운행|요일(?:에서|부터)[^.]*까지[^.]*중|\d{1,2}:\d\d|\d시", l): continue
            for m in re.finditer(r"(매주|매월|매달)?([^.\n]{0,14}?)((?:[월화수목금토일](?:요일)? ?(?:[ㆍ·,∙・]|또는|및|과|와) ?)*[월화수목금토일]요일)", l):
                뒤 = l[m.end():m.end() + 14]
                if re.search(r"^ ?(이|과|을|은|에|의|인)? ?[^,.]{0,8}(공휴일|겹|제외|개관|해당|경우)", 뒤) and not m[1]: continue
                if re.search("제외|공휴일", m[2]): continue
                if re.search("공휴일|국경일", l) and not re.search("매주|매월|매달", l[:m.start(3)]): continue
                날 = [c for c in 요 if re.search(c + r"(?:요일| ?(?:[ㆍ·,∙・]|또는|및|과|와))", m[3])]
                앞 = l[:m.start(3)]
                주 = re.findall(r"(첫|둘|두|셋|세|넷|네|마지막|[1-5])(?:째|번째)?\s*(?:주|[,ㆍ·∙및]|(?=[월화수목금토일]요일)| |$)", 앞[-30:]) if re.search("매월|매달|째", 앞[-32:]) else []
                if 주:
                    값.add("매월 " + "·".join(dict.fromkeys({"첫": "1", "둘": "2", "두": "2", "셋": "3", "세": "3", "넷": "4", "네": "4", "마지막": "끝"}.get(x, x) for x in 주)) + "째 " + "·".join(날) + "요일")
                elif m[1] == "매주" or re.search(r"(^\W*\d*\W*|정기 ?휴관일?\W*(은|:)?\s*|매주[^.]*)$", 앞) or "휴관" in l:
                    for d in 날: 값.add("매주 " + d + "요일")
                else: continue
                근거.append(l)
        if 값:
            주 = [d for d in 요 if f"매주 {d}요일" in 값]
            달 = sorted(v for v in 값 if v.startswith("매월"))
            v = ([f"매주 {주[0]}요일"] if len(주) == 1 else ["도서관·사정마다 다름(매주 " + "·".join(주) + ")"] if 주 else []) + 달
            return {"정기 휴관일": (" + ".join(v), 조, " / ".join(dict.fromkeys(근거)))}
    return {}


# ── 대출 ────────────────────────────────────────────
남의 = r"책두레|단체|기관|이동|순회|예약|기증|특별|장애|상호|단골|공무|비도서|시청각|DVD|전자책|장난감|구입|수집|복본|다자녀|임산부|우수|교사|교직원|타관|책나래|희망|변상"
def 대출(조들):
    r = {}
    for 조, 제목, b in 조들:
        if "대출" not in 제목 + b or re.search("기증|변상|수집|이동|순회|상실|배점|위탁|상호|단체|정의|제한|포상|예약|희망|교환|제적", 제목): continue
        for s in 문장(b):
            if "대출 연장 일수" not in r and re.search("연장|연기", s) and "위탁" not in s and not re.search(남의.replace("예약|", "").replace("특별|", ""), s):
                m = (re.search(r"(\d+) ?일(?:간|까지| ?이내| ?내|의)?[^.\d,]{0,22}?(?:연장|연기)", s) or
                     re.search(r"(?:연장|연기)[^.\d]{0,30}?(?:\d ?(?:회|차례|번)[^.\d]{0,20}?)?(\d+) ?일", s))
                if re.search("연장[은이]? ?(?:없|불가|하지 아니|할 수 없)", s) and not re.search("예약(?:한|된|이|자)|연체 중", s) and not re.search(r"\d ?일(?:간|까지|동안)?[^.]{0,8}연장할 수 있", s): r["대출 연장 일수"] = ("연장 없음", 조, s)
                elif m and re.search("포함", s[max(0, m.start() - 12):m.end()]): pass  # 처음 기간까지 더한 값
                elif m and not re.search("재대출|다시 대출", s[:m.end() + 8]): r["대출 연장 일수"] = (m[1] + "일", 조, s)
            if re.search("예약이 가능|예약할 수 있|예약은", s): continue
            남 = re.search(남의, s)
            m = re.search(r"(\d+) ?(?:권|책|점)(?!당)(?: ?\([^)]*\))? ?(?:이내|이하|까지|을 초과|를 초과|으로|로|이며|,|$|씩)", s)
            if m and (not 남 or 남.start() > m.start()) and "대출 책 수" not in r and "연체" not in s and not re.search("이상|예약", s[m.end():m.end() + 12]):
                앞 = s[:m.start()]
                일반 = re.search(r"일반 ?회원[^.]{0,10}?(\d+) ?권", s)
                if 일반: m, 앞 = 일반, ""
                통앞 = re.search(r"통합|모든|합하여|합산|전체|총", 앞) and not re.search("도서관별|관별|1관", 앞)
                if not re.search(r"\d+ ?권당", 앞):
                    r["대출 책 수"] = (("모두 더해 " if 통앞 and not re.search("통합 ?(회원|도서)", 앞) else "") + m[1] + "권", 조, s)
            if "대출 책 수(통합 한도)" not in r and not re.search("단체회원|장애", s[:15]):
                m = re.search(r"(?:통합|모든 도서관|합하여|합산|전체|총)[^.\d]{0,30}?(\d+) ?(?:권|책|점)", s)
                if m and "대출" in s + 제목: r["대출 책 수(통합 한도)"] = (m[1] + "권", 조, s)
            if "대출 기간" not in r:
                m = re.search(r"(?:대출 ?기간|반납 ?기간|대출 ?기한|반납 ?기한|대출일|대출한 ?(?:날|다음)|대출 ?다음|대출 받은 날|대출받은 날|권 이내|기간 ?:|일반 ?대출 ?:)[^.\d]{0,45}?(?:\d ?(?:회|인|명|권)[^.\d]{0,25}?)?(\d+) ?일(?!부터| ?연장| ?간 ?연장)", s)
                if m and (not 남 or 남.start() > m.end()) and not re.search("연장|연기|연체|재대출|다시|초과한|경과", s[:m.end() + 4]) :
                    r["대출 기간"] = (m[1] + "일", 조, s)
    return r


def 연체(조들):
    후보 = []
    for 조, 제목, b in 조들:
        if re.search("정의|이동|상실|변상|제적", 제목) and not re.search("정지|반납|반환|연체", 제목): continue
        ss = 문장(b)
        for i, s in enumerate(ss):
            if "각 호" in s: s = " / ".join(ss[i:i + 4])
            if re.search("사용 ?허가|이용 ?허가|시설의|수강", s): continue
            if not re.search(r"연체|기한|기간|기일|반납하지", s) or not re.search("정지|제한|금한|금지|중지|할 수 없|못", s): 
                if not re.search(r"^\W*\d?\W*.{0,25}연체.{0,40}(만큼|일수|배)", s) or not re.search("정지|연체|중지", 제목 + b): continue
            if re.search("연체료", s) and not re.search("만큼[^.]{0,12}정지|정지[^.]{0,30}만큼", s): continue
            if not re.search("연체|반납하지|미반납|경과|초과|위반|지난", s): continue
            배 = re.search(r"(\d|두|세) ?배", s)
            if re.search(r"(?:권수|책수|수량)\s*[×xX*✕]|[×xX*✕]\s*(?:연체 ?)?(?:대출 ?)?(?:권수|책수)|권수(?:를|에)[^.]{0,12}곱|(?:1|한) ?[권책] ?당|곱한|일수와 대출 ?도서 ?수에 비례", s): v, p = "연체 일수 × 권수", 3
            elif 배 and 배[1] != "1": v, p = "연체 일수의 " + {"두": "2", "세": "3"}.get(배[1], 배[1]) + "배", 3
            elif 배 or re.search(r"연체(?:한|된|가)? ?(?:기간|일수|일|날|기일|날짜|일 수)[^.]{0,18}?(?:만큼|동안|해당|동일|같은|상당)|일수 ?만큼|날 ?만큼|기간 ?만큼|일 ?만큼|연체(?:한|된)? ?(?:일수|기간)(?:를 정지[^/]*)?\s*(?:/|$)|연체 ?일수에 해당|(?:연체|경과)(?:된|한)? ?(?:일수|기간)[^.]{0,3}(?:상응|기간 ?동안)|정지 ?기간은 연체 ?(?:일수|기간)|연체 ?일수로", s): v, p = "연체 일수만큼", 3
            elif re.search(r"(\d+) ?(일|개월|월|년)(?:간|동안| ?이내|의)[^.]{0,20}(정지|중지|제한)", s) and not re.search("분실|훼손", s): v, p = "정한 기간 동안(일수에 따름 아님)", 2
            elif re.search("정지|중지", s): v, p = "정지만 적고 계산법 없음", 1
            else: continue
            if p == 3 and not 배:
                뒤 = " ".join(문장(b)[i:i + 2])
                c = (re.search(r"(?:최대|최장)[^.\d]{0,12}?(\d+) ?(일|개월|년)", 뒤) or
                     re.search(r"(?<!대출)(?<!대출 )기간은?[^.\d]{0,12}?(\d+) ?(일|개월|년)(?:을|를|이)? ?(?:넘|초과|이내)", 뒤))
                if c: v += f"(최대 {c[1]}{c[2]})"
            후보.append((p, v, 조, s))
    if not 후보: return {}
    p, v, 조, s = max(후보, key=lambda x: x[0])
    return {"연체 대출 정지": (v, 조, s)}


# ── 회원 자격 ───────────────────────────────────────
def 회원(조들):
    for 조, 제목, b in 조들:
        if re.search("상실|정지|취소|의무|정의|중지|변상|탈퇴|제한|감면|위원|기증|관리$|연체|반납|독촉", 제목): continue
        if "장난감" in 제목 + b: continue
        m = re.search(r"(?:회원[^.\n]{0,40}(?:자격|대상|가입할 수|될 수)|(?:대출|회원증)[^.\n]{0,40}(?:할 수 있는|받을 수 있는|대상)[^.\n]{0,20}(?:사람|자|이용자)|회원은 [^.\n]{0,30}(?:사람|자)|이용할 수 있는 (?:사람|자))", b)
        if not m or not re.search("회원|대출|자격", 제목 + b[:200]): continue
        if re.search("변동|통보|제시하|신고", b[m.start():m.end() + 40]) and "각 호" not in b[m.start():m.end() + 60]: continue
        t = b
        # 본인 확인 서류 목록은 자격이 아니다
        t = "\n".join(l for l in t.split("\n") if not re.search("증명서|등본|신분증|학생증|신청서|서류|제시", l) or re.search("주소를|거주하|근무하|재학 ?중|다니", l))
        f = []
        if re.search(r"주소를|주소지|주민등록[이을지가](?! ?등)|주민등록상|거주|시민|군민|구민|도민|주민(?!등록)", t): f.append("주민")
        if re.search("직장|근무|사업장|재직|직원", t): f.append("직장")
        if re.search("학교|재학|학생|대학", t): f.append("학교")
        if f == ["주민"] and re.search("내국인|「주민등록법」", t): f = ["전국 주민(사는 곳 안 가림)"]
        if f == ["주민"] and not re.search("거주|주소|주민등록|[시군구]민으로", t): continue
        if f and "주민" in f[0]: return {"회원 자격": ("·".join(f), 조, t[:900].replace("\n", " / "))}
    return {}


# ── 시간 ────────────────────────────────────────────
def 시각(s):
    s = re.sub(r"오전 ?(\d+)(?:시|:00)(?: ?(\d+)분)?", lambda m: f"{int(m[1]):02d}:{m[2] or '00'}", s)
    s = re.sub(r"(?:오후|저녁|밤) ?(\d+)(?:시|:00)(?: ?(\d+)분)?", lambda m: f"{int(m[1]) + 12 if int(m[1]) < 12 else 12}:{m[2] or '00'}", s)
    s = re.sub(r"(?<![\d:])(\d{1,2})시(?!간)(?: ?(\d+)분)?", lambda m: f"{int(m[1]):02d}:{m[2] or '00'}", s)
    return s
꼴 = re.compile(r"(\d{1,2}):(\d\d) ?(?:부터|[~∼～〜\-–―])? ?(\d{1,2}):(\d\d)")
def 시간(조들):
    for 조, 제목, b in 조들:
        if not re.search("시간|개관|휴관|이용", 제목) or re.search("이동|휴관일?$|대관|사용", 제목): continue
        r, 실, 어린 = {}, None, False
        for l in 시각(b).split("\n"):
            if re.search("이동 ?도서관|작은 ?도서관|장난감|스마트", l): 실 = "뺌"
            자리 = [(m.start(), "자료실 평일 시간") for m in re.finditer(r"(?<!디지털)(?<!전자)(?<!전자정보)(?<!어린이)(?<!유아)(?<!멀티미디어) ?(?:종합|일반|문헌|도서)? ?자료 ?(?:열람)?실", l)]
            자리 += [(m.start(), "열람실 평일 시간") for m in re.finditer(r"(?<!자료)(?<!자료 )(?:열람실|학습실)", l)]
            자리 += [(m.start(), "뺌") for m in re.finditer(r"어린이|디지털|전자정보|유아|멀티미디어|사무실|강좌|문화교실", l)]
            for m in 꼴.finditer(l):
                앞 = [x for x in sorted(자리) if x[0] < m.start()]
                if 앞: 실 = 앞[-1][1]
                사이 = l[:m.start()]
                끝말 = [x for x in re.finditer(r"평 ?일|주말|토|일요일|공휴일|동절기|하절기|월요일|화|금요일", 사이)]
                if 끝말 and re.search("주말|토|일요일|공휴일|동절기", 끝말[-1][0]) and not re.search(r"(?:월|화)요일? ?(?:부터|[~∼～\-]) ?(?:금|토|일)요일?[^~∼～]*$", 사이): continue
                if 끝말 and 끝말[-1][0] == "월요일" and re.search(r"월요일\W*$", 사이) and not re.search(r"[~∼～]\s*월요일", 사이): continue
                if 실 in (None, "뺌") or 실 in r: continue
                r[실] = (f"{int(m[1]):02d}:{m[2]}~{m[3]}:{m[4]}", 조, l)
            if 자리: 실 = sorted(자리)[-1][1]
        if r: return r
    return {}


def 한곳(광역, 기초):
    """전남·광주가 합쳐져 같은 시군구가 두 광역 이름으로 나뉘어 실려 있다. 셀 때는 한 곳으로 본다."""
    return ("전남광주" if 광역 in ("전라남도", "광주광역시", "전남광주통합특별시") else 광역) + "/" + 기초


def main():
    a = sys.argv[1:]
    if not a: sys.exit(__doc__)
    밑 = pathlib.Path(a[0]) / "data/ordinance"
    시험 = set(한곳(*x.split("/")) for x in json.loads((여기 / "모델준비/나눔.json").read_text(encoding="utf-8"))["조례_시험_시군구"])
    줄, 문, 뒤날, 본 = [], [], [], collections.Counter()
    곳들 = set()
    for r in csv.DictReader(open(밑 / "index.csv", encoding="utf-8-sig")):
        n, 곳 = r["자치법규명"], 한곳(r["광역"], r["기초"])
        if "도서관" not in n or 뺄이름.search(n) or r["기초"] == "_교육청": continue
        if r["기초"] == "_본청" and r["광역"] not in 기초없는곳: continue
        if r["시행일자"] > 기준일: 뒤날.append(f"{곳} {n}({r['시행일자']})"); continue
        곳들.add(곳); 본["법규"] += 1
        조들 = 조나누기((밑 / "text" / (r["경로"] + ".md")).read_text(encoding="utf-8"))
        값 = {}
        for f in (위원회, 휴관, 대출, 연체, 회원, 시간): 값.update(f(조들))
        for h in 항목들:
            if "--보기" in a and h in 값 and h == a[a.index("--보기") + 1] and re.search(a[a.index("--보기") + 2], 값[h][0]):
                print(곳, n, 값[h][1], "=>", 값[h][0], "::", 값[h][2][:400])
            if h in 값:
                v, 조, s = 값[h]
                줄.append([r["광역"], r["기초"], n, r["시행일자"], h, v, 조, "예" if 곳 in 시험 else "아니오"])
                문.append(s)
    if "--보기" in a: return
    if "--점검" in a:
        rnd = random.Random(int(a[a.index("--점검") + 1]))
        for h in 항목들:
            ids = [i for i, x in enumerate(줄) if x[4] == h]
            print(f"\n## {h} ({len(ids)}건 가운데 10)")
            for i in rnd.sample(ids, min(10, len(ids))): print(f"- {줄[i][1]} {줄[i][2][-14:]} {줄[i][6]} => [{줄[i][5]}] :: {문[i][:330]}")
        return
    out = 여기 / "모델준비/도움/조례-항목분포.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["광역", "기초", "법규 이름", "시행일", "항목", "값", "근거 조", "시험30곳인지"]); w.writerows(줄)
    print(f"본 법규 {본['법규']} · 시군구 {len(곳들)} · 뽑은 줄 {len(줄)} · 시행 전이라 뺀 것 {len(뒤날)}")
    if "--표" in a:
        print("시행 전:", "; ".join(뒤날)); print("시험 30곳 중 본 법규 없음:", sorted(시험 - 곳들))
        for h in 항목들:
            d = collections.defaultdict(list)
            for x in 줄:
                k = 한곳(x[0], x[1])
                if x[4] == h and (x[5], x[6]) not in d[k]: d[k].append((x[5], x[6]))
            if h == "연체 대출 정지":  # 조례는 '정지'만, 셈은 규칙에 있는 곳은 규칙 값으로 센다
                for k in d:
                    d[k] = [y for y in d[k] if "계산법 없음" not in y[0]] or d[k]
            c = collections.Counter(v for k in d for v in {y[0] for y in d[k]})
            N = len(d); 순 = sorted(c.items(), key=lambda x: (-x[1], x[0]))
            print(f"\n### {h}\n\n뽑힌 곳 {N} (시험 30곳 가운데 {len(시험 & set(d))})\n\n| 값 | 곳 수 | 비율 |\n|---|---|---|")
            for v, k in 순[:12]: print(f"| {v} | {k} | {k / N:.0%} |")
            if len(순) > 12: print(f"| 그 밖 {len(순) - 12}가지 | {sum(k for _, k in 순[12:])} | |")
            top = 순[0][0]
            다 = [(k, [y for y in d[k] if y[0] != top]) for k in sorted(시험 & set(d))]
            print("\n값을 못 뽑은 시험 시군구:", ", ".join(x.split("/")[1] for x in sorted(시험 - set(d))) or "없음")
            print(f"\n시험 30곳 가운데 흔한 값({top})과 다른 곳: " + (" / ".join(f"{k.replace('/', ' ')} {', '.join(f'{v}({j})' for v, j in y)}" for k, y in 다 if y) or "없음"))


if __name__ == "__main__":
    main()
