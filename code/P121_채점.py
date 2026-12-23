#!/usr/bin/env python3
"""P121 채점. 규칙은 model/시험/여러-도시-묻기/시험.md 4절. 정답은 저장소 밖에 있다(지문: 꾸러미/정답-지문.txt).
쓰기: python3 code/P121_채점.py <정답.csv(번호,값,이름)> <답.csv(번호,값,이름,근거)> [답.csv ...]"""
import csv, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from P121_방 import 읽기, 조들, 꾸러미

def 표읽기(p): return {r['번호'].strip(): r for r in csv.DictReader(open(p, encoding='utf-8-sig')) if (r['번호'] or '').strip()}
def 이름들(s): return {re.sub(r'^경기도\s*', '', x.strip()) for x in (s or '').split(';') if x.strip()}
def 수(s):
    try: return float(re.sub(r'[^\d.]', '', s or ''))
    except ValueError: return None
def 고른(s): return re.sub(r'[\sㆍ·‧]|\.md$', '', s or '')

def main():
    문항, 정답 = 표읽기(f'{꾸러미}/문항.csv'), 표읽기(sys.argv[1])
    법 = {}
    for k, v in 읽기().items():
        if k[0] == '경기도':
            for p, t in v:
                for 조, 글 in 조들(t): 법.setdefault((k[1], 고른(os.path.basename(p))), {}).setdefault(조, []).append(글)
    for p in sys.argv[2:]:
        답, 맞음, 헛, 빠짐, 댄것 = 표읽기(p), 0, 0, 0, 0
        print('==', p)
        for n, q in 문항.items():
            a, k = 답.get(n, {}), 정답[n]
            값맞 = 수(a.get('값')) is not None and 수(a.get('값')) == 수(k['값'])
            A, K = 이름들(a.get('이름')), 이름들(k['이름'])
            ok = 값맞 if q['답의 꼴'] == '수' else A == K if q['답의 꼴'] == '이름' else 값맞 and A == K
            맞음 += ok
            if not ok: print(f"  틀림 {n}: 답 {a.get('값')} {sorted(A - K)} 더함 / {sorted(K - A)} 빠짐 (정답 값 {k['값']})")
            if q['근거'] != '예': continue
            댐 = set()
            for g in (x for x in (a.get('근거') or '').split(';') if x.strip()):
                c = [y.strip() for y in g.split('|')] + ['', '']; 곳 = re.sub(r'^경기도\s*', '', c[0])
                m = re.search(r'제\d+조(?:의\d+)?', c[2]); 댄것 += 1; 댐.add(곳)
                글 = 법.get((곳, 고른(c[1])), {}).get(m.group(0) if m else '')
                if not 글 or not any(w in t for w in q['낱말'].split(';') for t in 글): 헛 += 1; print('  헛근거', n, g)
            빠짐 += len(A - 댐)
        print(f'  맞음 {맞음}/{len(문항)} · 댄 근거 {댄것} · 헛근거 {헛} · 근거 빠짐 {빠짐}')
if __name__ == '__main__': main()
