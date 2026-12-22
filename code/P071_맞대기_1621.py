#!/usr/bin/env python3
"""P071 둘째 바퀴 — 취소 사유 × 조문 갈래. 정의: lab/board/P071/정의_1621.md. 책 제목은 읽지도 찍지도 않는다.
쓰는 법: python3 code/P071_맞대기_1621.py [저장소들이 있는 폴더] [--read]"""
import csv, gzip, os, re, sys
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import P071_희망도서조문_1521 as P  # noqa: E402  (3~6절 글자 규칙)
ROOT = os.path.dirname(P.G)
# 첫_가 스크립트는 불러오면 통째로 돌아가므로 으뜸 갈래 표(정의_1521_가 3절)를 옮겨 적음
갈래글자 = [('가 이용자가 거둠', ['이용자', '본인요청']), ('나 구입예정', ['구입예정']), ('다 이미 소장', ['소장 도서']),
  ('라 이미 신청', ['이미 신청']), ('마 발행 5년', ['5년 경과']), ('바 세트·전집', ['세트', '전집']), ('사 못 구함', ['절판', '품절']),
  ('아', '수서부적합 수험서 전공서 문제집 워크북 필사 컬러링 악보 스프링 낱장 연속간행물'.split()), ('자 값', ['5만원']), ('차 출판사 이벤트', ['이벤트'])]
아 = [('아-1 맞지 않음', '수서부적합'), ('아-2 수험서·문제집', '수험서|문제집'), ('아-3 전공서', '전공서'), ('아-4 연속간행물', '연속간행물'),
      ('아-5 제본·낱장·컬러링', '스프링|낱장|컬러링'), ('아-6 필사·워크북·악보', '필사|워크북|악보')]
좁은 = {'다 이미 소장': '이미 소장', '마 발행 5년': '발행 연수', '바 세트·전집': '전집·여러 권', '사 못 구함': '품절·절판', '아-1 맞지 않음': '그 밖에 맞지 않음',
        '아-2 수험서·문제집': '수험서·문제집·참고서', '아-3 전공서': '교재·전공', '아-4 연속간행물': '잡지·연속간행물', '아-5 제본·낱장·컬러링': '꼴이 다른 책', '자 값': '비싼 책'}
넓은 = {**좁은, '나 구입예정': '구입·정리 중', '라 이미 신청': '구입·정리 중', '아-6 필사·워크북·악보': '꼴이 다른 책'}


def 사유(s):
    f = sorted((min(s.find(w) for w in ws if w in s), g) for g, ws in 갈래글자 if any(w in s for w in ws))
    g = f[0][1] if f else '카 그 밖'
    return next((n for n, p in 아 if re.search(p, s)), g) if g == '아' else g


def 제외글(bd):
    """희망도서 문장이 아닌 '제외한다' 문장 + '다음 각 호'면 뒤따르는 호"""
    bd = ''.join(x for x in re.split(r'(?=[①-⑳])', bd) if '기증' not in x)  # 정의 6절: 기증받을 때의 목록은 뺌(동작)
    S = re.split(r'(?<=다\.)', bd); out = []; 목적각호 = False
    for i, s in enumerate(S):
        if '제외한다' not in s or P.W.search(s): continue
        out.append(s)
        if '다음 각 호' in s:
            목적각호 |= '어긋나' in s
            out.append(re.split(r'[①-⑳]|##', ''.join(S[i + 1:]))[0])
    return ' '.join(out), 목적각호


def main():
    den, _ = P.Q.load(True)
    C = Counter(사유(r['취소사유']) for r in csv.DictReader(gzip.open(ROOT + '/culture-files/data/15092201/latest.csv.gz', 'rt', encoding='utf-8-sig')) if r['비치상태'] == '취소함')
    N = sum(C.values()); 거둠 = C['가 이용자가 거둠']
    print('취소', N, dict(sorted(C.items())), "| '아' 합", sum(v for k, v in C.items() if k[0] == '아'))
    목록, 목적, 옮8, 옮10, 조문, 숫자 = {}, set(), {}, {}, set(), {}
    for k, kind, nm, no, ti, bd in P.text():
        if k in P.Q.GONE or k[1].startswith('_') or not P.W.search(ti + ' ' + bd): continue
        조문.add(k); u = P.use(ti, bd); t = None
        if u == '신청' and P.CUT.search(bd): 목록[k] = t = bd
        elif u == '선정' and any(P.W.search(s) and re.search('어긋나|어긋날', s) and '제외' in s for s in re.split(r'(?<=다\.)', bd)):
            목적.add(k); t, 각호 = 제외글(bd)
            if not any(re.search(p, t) for p in P.CAT.values()): t = None  # 정의 6절: 갈래 글자가 하나도 없으면 안 옮김(강동)
            if t: 옮10[k] = t
            if t and 각호: 옮8[k] = t
            if t and P_READ: print('  옮길 글', k[1], '|', t)
        if t:
            y, e, m = P.YEAR.search(t), re.search(r'\((?:컴퓨터)[^)]*?(\d+)년\)', t), re.search(r'(\d+)만\s*원', t)
            숫자[k] = (y and y[1], e and e[1], m and m[1])
    print('조문', len(조문), '목록형', len(목록), '목적형', len(목적), '| 옮길 곳', sorted(k[1] for k in 옮8), sorted(k[1] for k in 옮10))
    for 판, 더 in (('6곳', {}), ('8곳', 옮8), ('10곳', 옮10)):
        T = {**목록, **더}; n = len(T); 남 = 목적 - set(더)
        print(f'\n=== {판} 판: 목록형 {n} [204곳 안 {sum(k in den for k in T)}] · 목적형 {len(남)} [{sum(k in den for k in 남)}] · 합 {n + len(남)}')
        H = {c: {k for k, t in T.items() if re.search(p, t)} for c, p in P.CAT.items()}
        print('  갈래', {c: len(v) for c, v in sorted(H.items(), key=lambda x: -len(x[1]))})
        print('  연수', Counter(숫자[k][0] for k in T), '분야 예외', Counter(숫자[k][1] for k in T), '금액', Counter(숫자[k][2] for k in T))
        for 이름, J in (('좁은', 좁은), ('넓은', 넓은)):
            곳 = {g: len(H[J[g]]) if g in J else 0 for g in C}
            if 이름 == '좁은' or 판 == '6곳':
                print(f'  [{이름}]', ' / '.join(f'{g} {C[g]}건→{J.get(g, "없음")} {곳[g]}곳' for g in sorted(C)))
            for x in sorted({1, n // 2, n // 2 + 1, n - 1, n}):
                a = sum(v for g, v in C.items() if 곳[g] >= x)
                print(f'    {이름} {x}곳 이상{"(절반 넘게)" if x == n // 2 + 1 else ""}: {a}건 = {100*a/N:.1f}% | 이용자가 거둔 것 빼면 {a}/{N-거둠} = {100*a/(N-거둠):.1f}%')
            z = sorted(sum(v for g, v in C.items() if g in J and k in H[J[g]]) for k in T)
            print(f'    {이름} 곳마다 덮는 건수', z, f'{100*z[0]/N:.1f}~{100*z[-1]/N:.1f}%')
            안 = [c for c in P.CAT if c not in {J[g] for g in C if g in J}]
            print(f'    {이름} 거꾸로: 취소 사유가 안 이어지는 조문 갈래 {len(안)}:', {c: len(H[c]) for c in 안})


if __name__ == '__main__':
    P_READ = P.READ
    main()
