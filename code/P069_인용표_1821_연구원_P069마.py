#!/usr/bin/env python3
"""결과물 초안의 문장마다 부른 주장 번호·상태를 뽑고, 문장 속 수가 그 주장 글에 있는지 본다(글자 맞대기).
쓰는 법: python3 code/P069_인용표_1821_연구원_P069마.py <초안.md>   → 표준 출력에 표. 연구실 저장소 안 파일만 읽는다.
어림말('셋에 하나쯤')은 기계로 못 맞춘다 — 사람이 읽는다."""
import os, re, sys, yaml
LAB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lab')
D = {}
for p in ('P069', 'P023', 'P071'):
    D.update({c['id']: c for c in yaml.safe_load(open(f'{LAB}/claims/{p}.yaml', encoding='utf-8'))})
for c in yaml.safe_load(open(f'{LAB}/board/P069/새주장_1821_연구원_P069마.yaml', encoding='utf-8')): D.setdefault(c['id'], c)
ID = re.compile(r'C\d{3}-\d\d'); TAG = re.compile(r'\[(법령|낱말|연구실 판단|검증 전)\]')
EST = re.compile(r'(?:열|셋|넷|다섯|여섯)에 (?:하나|둘|셋|넷)[^ ,.]*(?: 남짓| 넘게)?|두 배(?:쯤| 반쯤)?|한 배 반|열 줄 가운데 아홉 줄|절반')
NUM = re.compile(r'\d[\d,]*(?:\.\d+)?')


def nums(s):
    s = re.sub(r'^(?:\d+\. )|https?://\S+|제\d+(?:조|항|호|유형)|별표 \d+|\d+(?:번호|번|절)|100분의|\d{4}(?:-\d\d-\d\d|년(?: \d+월)?|[~→·] ?\d{4}년?)?', ' ', ID.sub(' ', s))
    return [n.rstrip(',') for n in NUM.findall(s)]


def main():
    out, bad, noid, st = [], [], [], {}
    sec, head = '', ''
    for l in open(sys.argv[1], encoding='utf-8').read().split('\n## 7.')[0].split('\n'):
        if l.startswith('#'): sec = l.lstrip('# ').split('—')[0].strip(); head = ''; continue
        if not l.strip() or not sec or re.match(r'\|[-|]+$', l) or sec.startswith('(가제)'): continue
        if l.startswith('|') and not head: head = l; continue
        ss = [l] if l.startswith('|') else re.split(r'(?<=다\.) |(?<=다\)\.) |(?<=\)\.) |(?<=\]\.) |(?<=\*\*\.) |(?<=다\.\*\*) ', l)
        for s in ss:
            ids = list(dict.fromkeys(ID.findall(s))); tag = TAG.findall(s) + (['연구실 판단'] if '연구실 판단]' in head else [])
            txt = ' '.join(D[i]['주장'] for i in ids).replace(',', '')
            miss = [n for n in nums(s) if not re.search(r'(?<![\d.])' + re.escape(n.replace(',', '')) + r'(?![\d]|\.\d)', txt)]
            t = re.sub(r'\s*\((?:C\d{3}[^()]*)\)', '', s).strip('- >').replace('|', ' / ').replace('**', '').strip(' /')
            q = ' · '.join(f"{i} {D[i]['상태']}" for i in ids) or '—'
            for i in ids: st[i] = D[i]['상태']
            if not re.search(r'[가-힣]', t): continue
            out.append(f"| {sec[:14]} | {t} | {q} | {' '.join(dict.fromkeys(tag))} |")
            if miss: bad.append((sec, t[:60], miss, ids))
            if not ids and not tag: noid.append((sec, t, nums(s), EST.findall(s)))
    print('| 절 | 문장 | 주장·상태 | 표시 |\n|---|---|---|---|'); print('\n'.join(out))
    e = lambda *a: print(*a, file=sys.stderr)
    e('문장', len(out), '주장', len(st), '확인 아닌 것', [i for i in st if st[i] != '확인'])
    e('--- 부른 주장 글에 없는 수'); [e(*b) for b in bad]
    e('--- 주장도 표시도 없는 문장'); [e(*b) for b in noid]


if __name__ == '__main__':
    main()
