#!/usr/bin/env python3
"""시연 휴관일 나눔 — 조문 짚기 시험(출품/시연/휴관일-나눔/시험.md 7절, 16~20절)의 표본 목록과 답 파일을 낸다.

쓰는 법 (LAB_DATA = gov-lib-data, culture-standard 가 든 폴더)
  python3 code/시연_휴관일나눔_조문짚기.py 표본   → 채점/조문짚기/표본.csv (볼 문서 목록만. 답은 내지 않음)
  python3 code/시연_휴관일나눔_조문짚기.py 연습   → 표본이 아닌 184곳에서 세 방법이 서로 같은 곳 수만 화면에
  python3 code/시연_휴관일나눔_조문짚기.py 답     → 답_해법.csv, 답_바닥선.csv, 답_바닥선2.csv
해법은 code/시연_휴관일나눔.py 의 find_doc 를 고치지 않고 부른다. 글자 대조이고 법적 판정이 아니다.
"""
import collections, csv, hashlib, importlib, os, random, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
MODE = sys.argv[1] if len(sys.argv) > 1 else ''; sys.argv = sys.argv[:1]
H = importlib.import_module('시연_휴관일나눔')
OUT = HERE + '/../출품/시연/휴관일-나눔/채점/조문짚기/'
KIND = {'조례': '조례', '규칙': '시행규칙'}
LAYER = {'조례에 요일이 적힘': None, '시행규칙에 요일이 적힘': None, '조례의 별표': '별표', '시행규칙의 별표': '별표', '시장·관장 등이 정함': '장이 정함'}
NONE = [('모름', '', '')]


def jo(s): return re.match(r'제\d+조(?:의\d+)?', s).group(0)


def tool(Q, V):
    """해법: 갈래와 고칠 곳. 갈래표는 시험.md 18절."""
    lab, hit = H.find_doc(Q, V)
    if lab not in LAYER: return NONE
    return sorted({(LAYER[lab] or KIND[x[0]], x[1], jo(x[4])) for x in hit})


def arts(Q, V):
    for r, a in sorted(V, key=lambda x: (x[0]['종류'] != '조례', x[0]['자치법규명'])):
        for no, ti, bd in a: yield r, no, ti + '\n' + Q.clean(bd)


def base1(Q, V):
    """바닥선 하나: 조례부터 읽어 '휴관' 낱말이 처음 나오는 조 하나."""
    return next(([(KIND[r['종류']], r['자치법규명'], jo(no))] for r, no, t in arts(Q, V) if '휴관' in t), NONE)


def base2(Q, V):
    """바닥선 둘: '휴관'과 '월~금요일'이 한 조에 함께 나오는 조 전부."""
    return sorted({(KIND[r['종류']], r['자치법규명'], jo(no)) for r, no, t in arts(Q, V) if '휴관' in t and re.search('[월화수목금]요일', t)}) or NONE


def main():
    Q, T = H.docs(); S = random.Random(2026).sample(sorted(T), 20)
    if len(T) != 204: raise SystemExit(f'204곳이 아님: {len(T)}')
    if MODE == '표본':
        with open(OUT + '표본.csv', 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f); w.writerow(['차례', '시도', '시군구', '종류', '자치법규명', '시행일자', '본문_경로', 'sha256_앞16'])
            I = list(csv.DictReader(open(H.LAB + '/gov-lib-data/data/ordinance/index.csv', encoding='utf-8-sig')))
            for i, k in enumerate(S, 1):
                n = 0
                for r in I:
                    g = Q.B.GJ if r['광역'] in ('전라남도', '광주광역시') else r['광역']
                    if (g, r['기초']) != k or '도서관' not in r['자치법규명'].replace(' ', ''): continue
                    p = 'data/ordinance/text/' + r['경로'] + '.md'; n += 1
                    w.writerow([i, *k, r['종류'], r['자치법규명'], r['시행일자'], p, hashlib.sha256(open(H.LAB + '/gov-lib-data/' + p, 'rb').read()).hexdigest()[:16]])
                print(i, *k, n)
    elif MODE == '연습':
        D = [k for k in sorted(T) if k not in S]; C = collections.Counter()
        for k in D:
            a, b, c = tool(Q, T[k]), base1(Q, T[k]), base2(Q, T[k])
            C['해법=바닥선1'] += a == b; C['해법=바닥선2'] += a == c; C['해법 모름'] += a == NONE
        print(len(D), dict(C))
    elif MODE == '답':
        for n, f in (('해법', tool), ('바닥선', base1), ('바닥선2', base2)):
            with open(OUT + f'답_{n}.csv', 'w', encoding='utf-8-sig', newline='') as fo:
                w = csv.writer(fo); w.writerow(['차례', '시도', '시군구', '문서종류', '문서', '조'])
                for i, k in enumerate(S, 1):
                    for x in f(Q, T[k]): w.writerow([i, *k, *x])
    else: raise SystemExit(__doc__)


if __name__ == '__main__': main()
