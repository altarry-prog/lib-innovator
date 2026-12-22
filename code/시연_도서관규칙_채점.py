"""채점: 시연_도서관규칙_채점.py <정답.json> <해법출력.json>  (규칙은 시험.md 3·5절)
정답.json = [{"광역","기초","정답":{"Q1":[{"문서","조","값"}...] , ... }}]  — "조문에 없음"은 빈 목록 []
"""
import json, re, sys
정 = {(r["광역"], r["기초"]): r["정답"] for r in json.load(open(sys.argv[1]))}
해 = {(r["광역"], r["기초"]): r for r in json.load(open(sys.argv[2]))}
assert 정.keys() == 해.keys(), "도시가 다르다"
조 = lambda s: re.sub(r"\s", "", str(s))
def 맞나(q, 답, 키):
    if 답["값"] == "조문에 없음" or not 키:
        return 답["값"] == "조문에 없음" and not 키
    for k in 키:
        if 조(k["문서"]) == 조(답["문서"]) and 조(k["조"]) == 조(답["조"]):
            if q in ("Q1", "Q5", "Q6"):
                return True
            v = re.search(r"\d+", str(k.get("값", "")))
            a = re.search(r"\d+", 답["값"])
            if (v and v.group()) == (a and a.group()):
                return True
    return False
for 이름 in ("해법", "바닥선ㄱ"):
    점, 없, 헛, 틀 = {}, 0, 0, []
    for c in 정:
        for q, 키 in 정[c].items():
            ok = 맞나(q, 해[c][이름][q], 키)
            점.setdefault(q, []).append(ok)
            if not 키:
                없 += 1; 헛 += 해[c][이름][q]["값"] != "조문에 없음"
            if not ok:
                틀.append((c[1], q, 해[c][이름][q]["값"], 해[c][이름][q]["조"]))
    합 = sum(map(sum, 점.values())); n = sum(map(len, 점.values()))
    print(이름, f"맞음 {합}/{n} = {100*합/n:.1f}%", {q: sum(v) for q, v in 점.items()}, f"헛근거 {헛}/{없}")
    print("  틀림:", 틀)
