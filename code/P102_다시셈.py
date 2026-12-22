#!/usr/bin/env python3
"""P102: 주장 C102-01~03 의 값과, 어긋남이 몇 곳이나 되는지. 수만 찍는다."""
import collections
import P102_목록맞춤 as P

print("총람 서울", sum(r["instAddr"].startswith("서울특별시") for r in P.총람),
      "/ 인허가 서울", sum(P.인주소(r).startswith("서울특별시") for r in P.인허가),
      "| 관리번호·자치단체 코드로 본 서울", sum(r["OPN_ATMY_GRP_CD"].startswith(("3", "611")) and P.인주소(r).startswith("서울") for r in P.인허가))
닫힘 = [r for r in P.인허가 if r["SALS_STTS_CD"] != "01"]
print("폐업·말소 줄", len(닫힘), "| 폐업일 2025~26", sum(r["CLSBIZ_YMD"][:4] in ("2025", "2026") for r in 닫힘),
      "| 폐업일 또는 폐쇄일 2025~26(상태 무관)",
      sum(r["CLSBIZ_YMD"][:4] in ("2025", "2026") or r["CLDH_YMD"][:4] in ("2025", "2026") for r in P.인허가),
      "| 폐업·말소이면서 폐업일도 폐쇄일도 없음", sum(not r["CLSBIZ_YMD"] and not r["CLDH_YMD"] for r in 닫힘))
밖 = [r for r in P.총람 if not r["instAddr"].startswith("서울특별시")]
답 = [(r, P.잇기(r)[2]) for r in 밖]
print("서울 밖 총람", len(밖), "이음", sum(a is not None for _, a in 답),
      "그중 걸린 줄이 모두 닫힘", sum(a is not None and a["SALS_STTS_CD"] != "01" for _, a in 답))
print("설립별 짝 없음", collections.Counter(r["fndnMnbdNm"] for r, a in 답 if a is None), collections.Counter(r["fndnMnbdNm"] for r in 밖))
휴 = [(r, a) for r, a in 답 if "휴관" in r["msmNm"]]
print("총람 이름에 '휴관'", len(휴), "인허가 상태", collections.Counter(a["SALS_STTS_NM"] if a else "짝 없음" for _, a in 휴))
c = collections.Counter(r["instId"] for r in P.총람)
print("기관 ID 빈칸", c[""], "| 두 번 넘게 쓴 ID", sum(v > 1 for k, v in c.items() if k))
