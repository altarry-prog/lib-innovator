#!/usr/bin/env python3
"""장서 통계 양식 시험 셋째. 정의: 출품/시연/장서통계-양식/시험.md '시험 셋째', 뽑는 차례: 검증꾸러미/시험셋째_정의.md
  python3 code/시연_장서통계양식_셋째.py 시험             표와 통과선 값
  python3 code/시연_장서통계양식_셋째.py 원행 <파일.csv>  0번 판의 장부와 뽑은 난수(답 값 없음)
모두 지어낸 도서관이다. 결과는 검증 전이다."""
import csv
import random
import sys

갈래들 = ["버림만", "없음", "어림", "보냄만", "정정만", "버림과보냄", "산출불가"]
치우친 = dict(zip(갈래들, [68, 18, 4, 2, 2, 2, 4]))
고른 = dict.fromkeys(갈래들, 1)
양식들 = ["가", "나", "나2", "라", "사", "아", "자", "차"]
상태들 = ["미입력", "없음", "값있음", "추정", "산출불가"]
가운데 = dict(p=.15, h=.5, s=.5, s사=None, q0=.0657, 빠=.0657, q=.0657, 침=.0029, w=.5)
난수칸 = ["u넘어감", "u생각", "u안내", "u영빈칸", "u이관빠뜨림", "u상태", "u어느상태", "u제적침", "u이관침", "u경고", "u비고"]


def 판(k, 섞임, 곳=1000):
    r = random.Random(f"20261223-셋째-{k}")
    for _ in range(곳):
        # 갈래와 상관없이 늘 같은 수만큼 뽑는다
        갈 = r.choices(갈래들, [섞임[g] for g in 갈래들])[0]
        버, 보, 앞, 늘 = r.randint(50, 5000), r.randint(50, 5000), r.randint(20000, 150000), r.randint(500, 8000)
        정 = r.choice([-1, 1]) * r.randint(1, 3000)
        배, 어긋, 몫, 부호 = r.uniform(.7, 1.3), r.random(), r.uniform(.01, .05), r.choice([-1, 1])
        z = dict(갈래=갈, 버림=버 if 갈 in ("버림만", "어림", "버림과보냄", "산출불가") else 0,
                 보냄=보 if 갈 in ("보냄만", "버림과보냄") else 0, 정정=정 if 갈 == "정정만" else 0, 앞해=앞, 늘어남=늘)
        z["아는버림"] = None if 갈 == "산출불가" else round(버 * 배) if 갈 == "어림" else z["버림"]
        z["올해"] = 앞 + 늘 - z["버림"] - z["보냄"] + z["정정"] + (부호 * round(앞 * 몫) if 어긋 < .2 else 0)
        for u in 난수칸:
            z[u] = r.random()
        yield z


def 침(x, u, e):
    return x * 10 if x and u < e else x


def 적기(양, z, m):
    """(상태, 제적, 이관). None 은 빈칸."""
    합침 = 양 != "라"
    if z["u넘어감"] < m["p"]:
        return ("미입력" if 양 == "라" else "", 0 if 양 == "가" else None, None)
    아는, 보 = z["아는버림"], z["보냄"]
    바른 = None if 아는 is None else 아는 + (보 if 합침 else 0)
    s = m["s사"] if 양 == "사" and m["s사"] is not None else m["s"]
    넣음 = 합침 if 양 in ("나2", "라", "사") and z["u안내"] < s else z["u생각"] >= m["h"]
    제 = None if 아는 is None else 아는 + (보 if 넣음 else 0)
    if 양 == "가":
        return ("", 침(제 or 0, z["u제적침"], m["침"]), None)
    if 양 != "라" and z["u영빈칸"] < m["q0"]:
        제 = {None: 0, 0: None}.get(제, 제)
    제 = 침(제, z["u제적침"], m["침"])
    if 양 in ("나", "나2"):
        return ("", 제, None)
    이 = None if 보 and z["u이관빠뜨림"] < m["빠"] else 침(보, z["u이관침"], m["침"])
    if 양 == "사":
        걸 = (이 or 0) > (제 or 0) and 제 is not None
        return ("", 제, 이) if not 걸 or z["u경고"] < m["w"] else ("", 바른, 보)
    상 = lambda v: {"어림": "추정", "산출불가": "산출불가"}.get(z["갈래"], "값있음" if v else "없음")
    태 = 상(제)
    if z["u상태"] < m["q"]:
        태 = [t for t in 상태들 if t != 태][int(z["u어느상태"] * 4)]
    수 = 제 or 0
    걸 = (태 in ("미입력", "산출불가", "없음") and 수 > 0) or (태 in ("값있음", "추정") and 수 == 0)
    return (태, 제, 이) if not 걸 or z["u경고"] < m["w"] else (상(바른), 바른, 보)


def 읽기(양, z, m):
    """'바름'·'모름'·'잘못', 그리고 보낸 책을 바르게 알았나."""
    바탕 = {"아": "가", "자": "나2", "차": "사"}.get(양, 양)
    태, 제, 이 = 적기(바탕, z, m)
    참 = z["버림"] + z["보냄"]
    이관앎 = 바탕 in ("라", "사") and 이 is not None and abs(이 - z["보냄"]) <= max(5, .01 * z["보냄"])
    if (제 is None and 바탕 != "라") or 태 in ("미입력", "산출불가"):
        return "모름", 이관앎
    x = (제 or 0) + ((이 or 0) if 바탕 == "라" else 0)
    if 바탕 != 양 and abs(z["앞해"] + z["늘어남"] - x - z["올해"]) > .01 * z["앞해"]:
        return "모름", 이관앎
    어림 = 태 == "추정" if 바탕 == "라" else z["갈래"] == "어림" and z["u비고"] < .1 and z["u넘어감"] >= m["p"]
    return ("바름" if abs(x - 참) <= max(5, (.3 if 어림 else .01) * 참) else "잘못"), 이관앎


def 재기(섞임, 양들=양식들, 판수=200, **바꿈):
    m = {**가운데, **바꿈}
    판마다 = {y: [] for y in 양들}
    모 = dict.fromkeys(양들, 0)
    앎, 보낸관 = dict.fromkeys(양들, 0), 0
    for k in range(판수):
        줄 = list(판(k, 섞임))
        보낸관 += sum(z["보냄"] > 0 for z in 줄)
        for y in 양들:
            본 = [읽기(y, z, m) for z in 줄]
            판마다[y].append(sum(a == "잘못" for a, _ in 본) / 10)
            모[y] += sum(a == "모름" for a, _ in 본)
            앎[y] += sum(b for (_, b), z in zip(본, 줄) if z["보냄"])
    return {y: dict(잘못=sum(v) / 판수, 모름=모[y] / 판수 / 10, 이관앎=100 * 앎[y] / max(1, 보낸관), 판=v) for y, v in 판마다.items()}


def 시험():
    for 이름, 섞 in (("치우친", 치우친), ("고른", 고른)):
        t = 재기(섞)
        print(f"== {이름}")
        for y, v in t.items():
            print(f"  {y:3} 조용한 잘못 {v['잘못']:.2f}  모름 {v['모름']:.2f}  바름 {100-v['잘못']-v['모름']:.2f}  보낸 책 앎 {v['이관앎']:.1f}")
        d = lambda a, b, n="잘못": t[a][n] - t[b][n]
        이김 = sum(a > b for a, b in zip(t["나2"]["판"], t["사"]["판"]))
        같음 = sum(a == b for a, b in zip(t["나2"]["판"], t["사"]["판"]))
        print(f"  V1 나2−사 {d('나2','사'):+.2f}%p, 사가 적은 판 {이김}/200 (같은 판 {같음}) | V2 사−아 잘못 {d('사','아'):+.2f} 모름 {d('사','아','모름'):+.2f}"
              f" | V3 사−라 잘못 {d('사','라'):+.2f} 모름 {d('사','라','모름'):+.2f} | V4 가−사 {d('가','사'):+.2f}")
    차 = lambda 섞=치우친, **b: (lambda t: t["나2"]["잘못"] - t["사"]["잘못"])(재기(섞, ("나2", "사"), 40, **b))
    print("== 뒤집히는 곳 (치우친 섞임, 40판, 나2 − 사 %p)")
    print("  h:", *(f"{h:.0%} {차(h=h):+.2f}" for h in (0, .25, .5, .75, 1)))
    print("  사의 안내 따름:", *(f"{s:.0%} {차(s사=s):+.2f}" for s in (.5, .75, 1)))
    print("  h 100% 이고 사의 안내 따름 100%:", f"{차(h=1, s사=1.0):+.2f}")
    for 이름, b in (("가운데", {}), ("사의 안내 따름 100%", dict(s사=1.0))):
        print(f"  보낸 책 있는 관의 몫({이름}):", *(f"{x}% {차({**치우친, '보냄만': x/2, '버림과보냄': x/2, '버림만': 72-x}, **b):+.2f}" for x in range(4, 41, 4)))


def 원행(밖):
    줄 = [{"번호": i, **{k: "" if v is None else round(v, 6) if isinstance(v, float) else v for k, v in z.items()}} for i, z in enumerate(판(0, 치우친), 1)]
    with open(밖, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, list(줄[0]))
        w.writeheader()
        w.writerows(줄)


if __name__ == "__main__":
    if sys.argv[1:] == ["시험"]:
        시험()
    elif len(sys.argv) == 3 and sys.argv[1] == "원행":
        원행(sys.argv[2])
    else:
        sys.exit(__doc__)
