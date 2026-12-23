#!/usr/bin/env python3
"""곧 바뀔 조문을 근거로 쓴 문항 찾기 (2026-12-24 03:25 심화).

gov-lib-data data/law/<법 이름>/<시행일>_<일련번호>.md 가운데 시행일이 오늘 뒤인 판이 있는 법을 찾고,
문항이 근거로 든 조의 글이 지금 판과 앞으로 시행될 판에서 다른지 맞댄다(<개정 …> 꼬리표와 빈칸은 빼고 견줌).
쓰기: python3 code/모델준비_바뀔조문.py <gov-lib-data 경로> [--오늘 YYYYMMDD] [--쓰기]
  --쓰기 를 주면 모델준비/도움/바뀔-조문.csv 를 새로 쓴다. 문항 파일은 건드리지 않는다.
"""
import sys, os, re, json, glob, csv, datetime

def 조들(글):
    글 = 글.split('\n## 부칙')[0]
    out = {}
    for m in re.finditer(r'\n#* *제(\d+)조(의\d+)?[ (].*?(?=\n#* *제\d+조(?:의\d+)?[ (]|\Z)', '\n' + 글, re.S):
        본 = re.sub(r'<[^>]*\d{4}[^>]*>', '', m.group(0))
        본 = re.sub(r'\[[^\]]*\d{4}[^\]]*\]', '', 본)
        out[m.group(1) + (m.group(2) or '')] = re.sub(r'\s+', '', 본)
    return out

def main():
    루트 = sys.argv[1]
    오늘 = datetime.date.today().strftime('%Y%m%d')
    if '--오늘' in sys.argv: 오늘 = sys.argv[sys.argv.index('--오늘') + 1]
    법 = {}
    for d in sorted(glob.glob(os.path.join(루트, 'data/law/*/'))):
        판 = sorted(os.path.basename(f) for f in glob.glob(d + '*.md'))
        뒤 = [p for p in 판 if p[:8] > 오늘]; 앞 = [p for p in 판 if p[:8] <= 오늘]
        if 뒤 and 앞:
            이름 = os.path.basename(d.rstrip('/'))
            법[이름] = (조들(open(d + 앞[-1], encoding='utf-8').read()), 조들(open(d + 뒤[0], encoding='utf-8').read()), 앞[-1][:8], 뒤[0][:8])
    이름들 = sorted((os.path.basename(d.rstrip('/')) for d in glob.glob(os.path.join(루트, 'data/law/*/'))), key=len, reverse=True)
    줄 = []
    for f in sorted(glob.glob('모델준비/시험/*.jsonl') + glob.glob('모델준비/학습/*.jsonl') + glob.glob('모델준비/대기/*.jsonl')):
        for l in open(f, encoding='utf-8'):
            if not l.strip(): continue
            d = json.loads(l)
            근 = d.get('근거')
            조각 = [(g.get('출처', ''), g.get('위치', '')) for g in 근] if isinstance(근, list) else [(str(근), str(근))]
            for 출처, 위치 in 조각:
                # 가장 긴 이름부터 맞춰 '도서관법 시행령'이 '도서관법'으로 잡히지 않게 한다
                맞 = next((n for n in 이름들 if n in 출처), None)
                if 맞 not in 법: continue
                지금, 나중, 지금일, 나중일 = 법[맞]
                위치글 = 위치 if isinstance(근, list) else 출처.split(맞, 1)[1]
                for m in re.finditer(r'제(\d+)조(의\d+)?', 위치글):
                    k = m.group(1) + (m.group(2) or '')
                    if 지금.get(k) != 나중.get(k):
                        줄.append([f, d.get('번호') or d.get('id'), 맞, '제%s조%s' % (m.group(1), m.group(2) or ''), 지금일, 나중일,
                                  '조 없어짐' if k not in 나중 else '글 바뀜'])
    줄 = sorted(set(map(tuple, 줄)))
    print('앞으로 시행될 판이 있는 법:', ', '.join('%s(%s)' % (k, v[3]) for k, v in 법.items()))
    print('근거 조가 바뀌는 문항:', len(set((r[0], r[1]) for r in 줄)))
    for r in 줄: print(' ', *r)
    if '--쓰기' in sys.argv:
        with open('모델준비/도움/바뀔-조문.csv', 'w', encoding='utf-8', newline='') as w:
            c = csv.writer(w); c.writerow(['파일', '번호', '법', '조', '지금 판 시행일', '바뀌는 날', '어떻게'])
            c.writerows(줄)
if __name__ == '__main__': main()
