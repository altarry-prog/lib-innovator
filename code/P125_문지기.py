"""P125 문지기: 표본 80곳을 뽑고 쉬운 방법(숫자 맞대기)을 잰다. 조문 덩이도 뽑아 읽을 수 있게 낸다.
쓰는 법: python3 code/P125_문지기.py [gov-lib-data 경로] [--조문]"""
import csv, os, random, re, sys, glob
인자 = [a for a in sys.argv[1:] if not a.startswith('--')]
G = 인자[0] if 인자 else '/home/claude/gov-lib-data'
T = G + '/data/ordinance/text'

def 표본():
    r = list(csv.DictReader(open(G + '/data/reading-rooms/list.csv', encoding='utf-8-sig')))
    r = [x for x in r if x['loanPsbltyBkmtrCnt'].strip() and x['loanPsbltyDayCnt'].strip()]
    r.sort(key=lambda x: (x['lclgvNm'], x['pblibNm'], x['pblibRoadNmAddr']))
    return len(r), random.Random(125).sample(r, 80)

def 폴더(x):
    시도, _, 시군구 = x['lclgvNm'].partition(' ')
    if re.search('교육청|교육지원청', x['operInstNm']): return f'{시도}/_교육청'
    return f'{시도}/{시군구}'

def 파일들(x):
    작은 = x['pblibTypeNm'] == '작은도서관'
    out = []
    for f in sorted(glob.glob(f'{T}/{폴더(x)}/*/*.md')):
        n = os.path.basename(f)
        if '도서관' not in n or '학교' in n: continue
        if '작은도서관' in n and not 작은: continue
        out.append(f)
    return out

def 조들(f):
    t = open(f, encoding='utf-8').read()
    return [p for p in re.split(r'(?m)^(?=#*\s*\**제\d+조)', t) if '대출' in p]

def 숫자(fs):
    권, 일 = set(), set()
    for f in fs:
        for p in 조들(f):
            권 |= {int(a) for a in re.findall(r'(\d+)\s*(?:권|책|점)', p)}
            일 |= {int(a) for a in re.findall(r'(\d+)\s*일', p)}
    return 권, 일

def 합(a, b):
    return '넘음·다름' if '넘음·다름' in (a, b) else '맞음' if '맞음' in (a, b) else '조문에 없음'

def 쉬운(x):
    권, 일 = 숫자(파일들(x))
    f = lambda v, s: '조문에 없음' if not s else '맞음' if int(v) in s else '넘음·다름'
    return 합(f(x['loanPsbltyBkmtrCnt'], 권), f(x['loanPsbltyDayCnt'], 일))

if __name__ == '__main__':
    n, S = 표본()
    print('두 칸 찬 줄', n, '표본', len(S), '지자체', len({폴더(x) for x in S}))
    모음 = {}
    for x in S: 모음.setdefault(폴더(x), []).append(x)
    for k, v in sorted(모음.items()):
        print('\n##', k, [(x['pblibNm'], x['loanPsbltyBkmtrCnt'], x['loanPsbltyDayCnt'], x['totCrtrYmd'], 쉬운(x)) for x in v])
        fs = 파일들(v[0]); print('   파일', [os.path.basename(f) for f in fs])
        if '--조문' in sys.argv:
            for f in fs:
                for p in 조들(f):
                    if re.search(r'\d+\s*(권|책|점|일)|관장이|시장이|구청장이|군수가|따로 정|조정', p):
                        머리 = re.sub(r'\s+', ' ', p)
                        if re.search('대출', 머리[:60]) or re.search(r'\d+\s*(권|책|점)', 머리):
                            print('   -', 머리[:750])
