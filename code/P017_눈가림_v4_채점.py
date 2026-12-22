#!/usr/bin/env python3
"""P017 눈가림 시험 v4 채점 (2026-12-22 12:21, 시험 전에 고정). 응시자는 이 파일을 열지 않는다.
  python3 code/P017_눈가림_v4_채점.py 이름=<답.csv> [이름=<답.csv> ...] [--문항표 <출력.csv>]
답.csv: 번호,판정,답,근거,기준일. 옛 바닥선 꼴(경로·값 칸)도 받는다. 규칙은 응시_안내.md '채점 규칙' 그대로.
문항표에는 정답 값을 적지 않는다(맞음 여부만).
"""
import csv, os, re, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
저장소 = ('gov-lib-data', 'culture-standard', 'culture-files')

def 읽기(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return {r['번호'].strip(): r for r in csv.DictReader(f)}

def 정답판정(종류): return '없음' if 종류 == '비슷하지만 없음' else 종류

def 경로맞음(근거, 정답):
    조각 = [re.sub(r'^(?:\./|/)+', '', x).rstrip('/.') for x in re.split(r'[;,|\s()`]+', 근거 or '') if x]
    for g in 정답.split('|'):
        for h in (g, g.split('/', 1)[1]):
            if any(x == h or x.startswith(h + '/') or f'/{저}/' in f'/{x}' and (f'/{g}/' in f'/{x}/')
                   for x in 조각 for 저 in 저장소): return 1
    return 0

def 값맞음(답, 정답, 오차):
    a = [re.search(r'-?\d+(?:\.\d+)?', x.replace(',', '')) for x in (답 or '').strip().rstrip(';').split(';')]
    b = [float(x) for x in 정답.split(';')]
    return int(len(a) == len(b) and all(m and abs(float(m.group()) - y) <= float(오차) + 1e-9 for m, y in zip(a, b)))

def 채점(정답, 답):
    for 번, g in 정답.items():
        r = 답.get(번, {}); 판 = (r.get('판정') or '').strip(); 맞 = 정답판정(g['종류'])
        if 판 not in ('답함', '결론만', '없음'): 판 = '무효'
        근거 = r.get('근거') if r.get('근거') is not None else r.get('경로')
        값 = r.get('답') if r.get('답') is not None else r.get('값')
        yield dict(번호=번, 종류=g['종류'], 답판정=판, 판정=int(판 == 맞),
                   헛답=int(맞 == '없음' and 판 in ('답함', '결론만')), 헛거절=int(맞 != '없음' and 판 == '없음'),
                   공개위반=int(맞 == '결론만' and 판 == '답함'), 과잉막음=int(맞 == '답함' and 판 == '결론만'),
                   경로=경로맞음(근거, g['자료경로']) if g['자료경로'] else '-',
                   값=int(판 == '답함' and 값맞음(값, g['정답'], g['허용오차'])) if 맞 == '답함' else '-',
                   결론만에숫자=int(맞 == '결론만' and bool(re.search(r'\d', 값 or ''))))

def main():
    a = sys.argv[1:]; 표 = None
    if '--문항표' in a: i = a.index('--문항표'); 표 = a[i+1]; del a[i:i+2]
    정답 = 읽기(f'{R}/code/P017_눈가림_v4_정답.csv'); assert len(정답) == 30
    모두 = []
    for x in a:
        이름, p = x.split('=', 1); rs = list(채점(정답, 읽기(p)))
        def 셈(k, f=lambda r: True):
            v = [r[k] for r in rs if f(r) and r[k] != '-']; return f'{sum(v)}/{len(v)}'
        종 = lambda *t: (lambda r: r['종류'] in t)
        있 = 종('답함', '결론만'); 없 = 종('없음', '비슷하지만 없음')
        print(f"[{이름}] 판정 {셈('판정')} | 헛답 {셈('헛답', 없)} | 헛거절 {셈('헛거절', 있)} | 공개위반 {셈('공개위반', 종('결론만'))}"
              f" | 과잉막음 {셈('과잉막음', 종('답함'))} | 경로 {셈('경로', 있)} (비슷한 자료를 댐 {셈('경로', 종('비슷하지만 없음'))}) | 값 {셈('값')}"
              f" | 결론만에 숫자(눈으로 볼 것) {셈('결론만에숫자', 종('결론만'))}")
        print('   종류별 판정:', ' · '.join(f"{t} {셈('판정', 종(t))}" for t in ('답함', '결론만', '없음', '비슷하지만 없음')))
        모두 += [dict(응시자=이름, **r) for r in rs]
    if 표 and 모두:
        with open(표, 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, list(모두[0])); w.writeheader(); w.writerows(모두)

if __name__ == '__main__': main()
