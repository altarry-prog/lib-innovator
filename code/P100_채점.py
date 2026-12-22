"""P100 시험 ② 그냥 AI 답 채점 — 시험.md 4·6·7절 그대로. 정답은 비공개라 기본으로는 판정만 찍는다.
쓰는 법: GOVLIB=<gov-lib-data> CSTD=<culture-standard> python3 code/P100_채점.py <facilities.csv(저장소 밖)> <답.txt> [<답.txt> …] [--값]
--값 은 비율까지 찍는다. 그 값은 저장소에 싣지 않는다(정답 이용조건 '확인 필요').
목록만 낼 때: python3 code/P100_채점.py --목록 <낼 파일>
"""
import csv, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import P035_시군구 as sg
import P100_바닥선 as b


def 이름표():  # P100_바닥선.main 의 고친 뒤 이름표와 같다
    s = sg.std_public()
    표준 = {(a, g) for a, g in zip(s['시도'], s['시군구']) if re.fullmatch('[가-힣]+(시|군|구)', str(g)) and g not in b.틀린이름}
    표준 = {(a, g) for a, g in 표준 if g not in sg.SIDO and g not in sg.SIDO_X}
    통합 = {(a, g) for a, g in sg.all_sigungu() if g not in sg.SIDO and g not in sg.SIDO_X}
    있는 = {g for _, g in 표준}
    pairs = 표준 | {(a, g) for a, g in 통합 if g not in 있는 or g in b.같은이름}
    return {b.맞춤(a, g) for a, g in pairs if re.fullmatch('[가-힣]+(시|군|구)', g)}


def main():
    모두 = 이름표()
    if sys.argv[1] == '--목록':
        with open(sys.argv[2], 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f); w.writerow(['시도', '시군구']); w.writerows(sorted(모두))
        print('목록', len(모두)); return
    값 = '--값' in sys.argv
    인자 = [a for a in sys.argv[1:] if a != '--값']
    A, _, _ = b.정답(인자[0], ('2023', '2024', '2025'))
    걸림 = False
    for p in 인자[1:]:
        줄 = [x.strip() for x in open(p, encoding='utf-8-sig') if x.strip()]
        P, 버림 = set(), []
        for x in 줄:
            if x.startswith('#') or x.replace(' ', '') == '시도,시군구': continue
            t = tuple(y.strip() for y in x.split(',')[:2])
            P.add(t) if t in 모두 else 버림.append(x)
        print(f'== {p}')
        for x in 줄:
            if x.startswith('#'): print('  ', x)
        print(f'  짚음 {len(P)}곳, 목록에 없어 버린 줄 {len(버림)}: {버림[:5]}')
        if not P: print('  빈 답 — 다시 돌림'); continue
        t = len(P & A); 맞, 찾 = t / len(P) * 100, t / len(A) * 100
        if 값: print(f'  [싣지 않음] 맞게 짚음 {맞:.1f}%, 찾음 {찾:.1f}%')
        막 = 맞 >= 65 and 찾 >= 55
        걸림 |= 막
        print('  두 선(70·60)을', '넘음' if 맞 >= 70 and 찾 >= 60 else '못 넘음', '| 7절 문지기(65 이상 그리고 55 이상)에', '걸림' if 막 else '안 걸림',
              '| 해법이 이 답보다 10%포인트 높을 자리', '없음' if 맞 > 90 else '있음')
    print('판정(시험 ② 몫):', '시작 안 함' if 걸림 else '그냥 AI 는 막지 않음(묶기 정답이 없으면 여전히 못 섬)')


if __name__ == '__main__':
    main()
