#!/usr/bin/env python3
"""시험 묶음이 '뜻을 몰라도 맞히는 요령'에 얼마나 뚫리는지 잰다 (2026-12-24 21:25 심화가 만듦).

쓰는 법: python3 code/모델준비_요령검사.py 모델준비/대기/시험-없음-5판.jsonl [파일 ...]
         python3 code/모델준비_요령검사.py            (스스로 보기)
설계 글: lab/board/_모델준비/2026-12-24-2125-심화-감사와-요령검사.md

재는 요령(모두 물음의 뜻을 읽지 않는다). 값은 '그 요령으로 맞히는 문항 비율의 기대값'.
  가) 늘없음      : '알 수 없다' 보기가 있으면 늘 그것을 고른다.
  나) 지문수      : 지문(또는 물음 속 표)에 수가 나오는 보기 가운데 아무거나, 없으면 '알 수 없다'.
  다) 걸린수로가름: '지문에 수가 나오는 보기가 몇 개인가'만 보고 없음/있음을 가른다(가름 정확도).
  라) 묶음자리    : 같은 지문묶음 안에서 몇 번째 문항인가(첫·끝)만 보고 없음/있음을 가른다(가름 정확도).
  마) 가운데값    : 보기 넷이 모두 수 하나씩일 때 작은 쪽부터 2·3번째만 고른다(정답이 가운데 둘인 비율).
  바) 긴보기      : 홀로 가장 긴 보기를 고른다(없으면 아무거나).
  사) 흔한자리    : 가장 흔한 정답 자리만 고른다.
문턱(넘으면 종료값 1). 문항이 12 미만인 잣대는 건너뛴다.
  가) 45%   나) 45%   다)·라) '모두 있음이라고 하기'보다 10%p 넘게 높으면   마) 65%   바) 35%   사) 40%
"""
import json, re, sys, collections

없음말 = ("알 수 없다", "정해져 있지 않다", "정하고 있지 않다", "나와 있지 않다")


def 수(s):
    s = re.sub(r"<개정[^>]*>", "", s).replace(",", "")
    return set(re.findall(r"\d+(?:\.\d+)?", s))


def 잰다(items):
    N = len(items)
    r = {}
    없음있는 = []
    for d in items:
        보기 = d.get("보기", [])
        k = [i for i, b in enumerate(보기, 1) if any(w in b for w in 없음말)]
        if len(k) == 1:
            없음있는.append((d, k[0]))
    # 가) 나) 다)
    if len(없음있는) >= 12:
        M = len(없음있는)
        r["가) 늘없음"] = (sum(1 for d, k in 없음있는 if d["정답"] == k) / M, 0.45, M)
        맞 = 0.0
        걸린 = []
        for d, k in 없음있는:
            글 = d.get("지문") or d.get("물음", "")
            글수 = 수(글)
            hit = [i for i, b in enumerate(d["보기"], 1) if i != k and 수(b) and 수(b) <= 글수]
            if not hit:  # 수 보기가 없으면 보기 글이 지문에 그대로 있는지
                hit = [i for i, b in enumerate(d["보기"], 1) if i != k and not 수(b) and b.strip() and b.strip() in 글]
            걸린.append((len(hit), d["정답"] == k))
            if hit:
                맞 += (1 / len(hit)) if d["정답"] in hit else 0
            else:
                맞 += 1 if d["정답"] == k else 0
        r["나) 지문수"] = (맞 / M, 0.45, M)
        바탕 = max(sum(1 for _, t in 걸린 if t), sum(1 for _, t in 걸린 if not t)) / M
        by = collections.defaultdict(lambda: [0, 0])
        for c, t in 걸린:
            by[c][0 if t else 1] += 1
        r["다) 걸린수로가름"] = (sum(max(v) for v in by.values()) / M, 바탕 + 0.10, M)
        # 라) 묶음자리 — 파일에 적힌 차례대로
        묶 = collections.defaultdict(list)
        for d, k in 없음있는:
            if d.get("지문묶음") or d.get("지문"):
                묶[d.get("지문묶음") or d.get("지문")].append(d["정답"] == k)
        if 묶:
            T = sum(len(v) for v in 묶.values())
            끝 = sum(sum(1 for i, t in enumerate(v) if t == (i == len(v) - 1 and len(v) > 1)) for v in 묶.values())
            첫 = sum(sum(1 for i, t in enumerate(v) if t == (i == 0 and len(v) > 1)) for v in 묶.values())
            홑 = sum(sum(1 for t in v if t == (len(v) == 1)) for v in 묶.values())
            b2 = max(sum(sum(v) for v in 묶.values()), T - sum(sum(v) for v in 묶.values())) / T
            r["라) 묶음자리"] = (max(끝, 첫, 홑) / T, b2 + 0.10, T)
    # 마)
    차례 = collections.Counter()
    for d in items:
        보기 = d.get("보기", [])
        vals = []
        for b in 보기:
            m = re.findall(r"-?\d+(?:\.\d+)?", b.replace(",", ""))
            vals.append(float(m[0]) if len(m) == 1 else None)
        if len(보기) == 4 and None not in vals and len(set(vals)) == 4:
            차례[sorted(vals).index(vals[d["정답"] - 1]) + 1] += 1
    n = sum(차례.values())
    if n >= 12:
        r["마) 가운데값"] = ((차례[2] + 차례[3]) / n, 0.65, n)
        r["   (정답의 크기 차례 1·2·3·4)"] = tuple(차례[i] for i in (1, 2, 3, 4))
    # 바) 사)
    if N >= 12:
        맞 = 0.0
        긴 = [d for d in items if not any(w in b for b in d["보기"] for w in 없음말)]  # 없음 보기가 든 문항은 가)가 잰다
        for d in 긴:
            L = [len(b) for b in d["보기"]]
            top = [i for i, x in enumerate(L, 1) if x == max(L)]
            맞 += 1 if top == [d["정답"]] else (0.25 if len(top) > 1 else 0)
        if len(긴) >= 12:
            r["바) 긴보기"] = (맞 / len(긴), 0.35, len(긴))
        자리 = collections.Counter(d["정답"] for d in items)
        r["사) 흔한자리"] = (max(자리.values()) / N, 0.40, N)
    return r


def 보고(name, items):
    r = 잰다(items)
    넘음 = 0
    print(f"== {name} · 문항 {len(items)}")
    for k, v in r.items():
        if len(v) == 3 and isinstance(v[1], float):
            흠 = v[0] > v[1] + 1e-9
            넘음 += 흠
            print(f"  {k}: {v[0]*100:.1f}% (문턱 {v[1]*100:.0f}%, 잰 문항 {v[2]}){'  <-- 넘음' if 흠 else ''}")
        else:
            print(f"  {k}: {v}")
    return 넘음


if __name__ == "__main__":
    if len(sys.argv) == 1:  # 스스로 보기: 지어낸 조문(실제 법규가 아님)
        g = "제0조(본보기) ① 대출 기간은 14일로 하고 7일 연장할 수 있다. ② 대출 권수는 5권으로 한다."
        나쁜, 좋은 = [], []
        for i in range(12):
            없 = i % 3 == 0
            # 나쁜 꼴: 없음 문항의 보기 수는 지문에 없고, 있음 문항은 정답만 지문에 있다
            나쁜.append({"지문": g, "보기": ["99일", "88일", "77일", "위 조문만으로는 알 수 없다"] if 없 else ["14일", "99일", "88일", "위 조문만으로는 알 수 없다"], "정답": 4 if 없 else 1})
            # 좋은 꼴: 어느 쪽이든 지문에 있는 수가 보기에 둘
            좋은.append({"지문": g + str(i), "보기": ["7일", "5일", "99일", "위 조문만으로는 알 수 없다"] if 없 else ["14일", "7일", "99일", "위 조문만으로는 알 수 없다"], "정답": 4 if 없 else 1})
        a, b = 잰다(나쁜), 잰다(좋은)
        assert a["나) 지문수"][0] == 1.0 and a["다) 걸린수로가름"][0] == 1.0, a
        assert b["나) 지문수"][0] < 0.45 and b["다) 걸린수로가름"][0] <= b["다) 걸린수로가름"][1], b
        print("스스로 보기 통과(나쁜 꼴은 100% 뚫리고 좋은 꼴은 문턱 아래)")
        # 2027-01-03 심화: 파일을 주지 않으면 문항은 하나도 재지 않는다 — 이 종료값 0 을 "요령검사 통과"로 적지 않는다.
        print("※ 파일을 주지 않아 문항은 재지 않았습니다. 시험 전체는: python3 code/모델준비_요령검사.py 모델준비/시험/*.jsonl")
        sys.exit(0)
    총 = 0
    for p in sys.argv[1:]:
        items = [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
        총 += 보고(p, items)
    sys.exit(1 if 총 else 0)
