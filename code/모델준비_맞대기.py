#!/usr/bin/env python3
"""검증원이 제 답을 다 적은 뒤에만 만든 쪽 답을 보여 준다.
쓰는 법: python3 code/모델준비_맞대기.py <물음 파일> <내답 파일> <봉인 파일> <맞댐 파일>
- 내답 파일에 물음 파일의 모든 id 가 있고 '내답' 칸이 비어 있지 않아야 한다. 아니면 멈춘다.
- 맞댐 파일에는 id·질문·근거·내답·만든답 을 한 줄씩 쓴다.
"""
import json, sys

def 읽기(길):
    return [json.loads(줄) for 줄 in open(길, encoding="utf-8") if 줄.strip()]

def main():
    물음길, 내답길, 봉인길, 맞댐길 = sys.argv[1:5]
    물음 = 읽기(물음길)
    내답 = {r["id"]: r for r in 읽기(내답길)}
    빠짐 = [q["id"] for q in 물음 if not str(내답.get(q["id"], {}).get("내답", "")).strip()]
    if 빠짐:
        sys.exit(f"내답이 빠진 문항 {len(빠짐)}개: {빠짐[:5]} — 다 적은 뒤 다시 돌린다")
    봉인 = {r["id"]: r for r in 읽기(봉인길)}
    with open(맞댐길, "w", encoding="utf-8") as f:
        for q in 물음:
            i = q["id"]
            f.write(json.dumps({"id": i, "질문": q["질문"], "근거": q.get("근거"),
                                "내답": 내답[i]["내답"], "만든답": 봉인[i]["답"]}, ensure_ascii=False) + "\n")
    print(f"맞댐 {len(물음)}줄 → {맞댐길}")

if __name__ == "__main__":
    main()
