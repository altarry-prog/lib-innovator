#!/usr/bin/env python3
"""P114 제적 기준 한 표 — 대상 추리기, 표본 뽑기, 문제 꾸러미, 한도 값 정규식.
정의: 출품/시연/제적-기준-한-표/시험.md 3~4절.
쓰는 법: python3 code/P114_꾸러미.py <gov-lib-data 경로> [--전문 <저장소 밖 폴더>]
--전문 을 주면 그냥 시킨 AI 방에 넣을 대상 법규 전문(부칙·별표 뺌)을 그 폴더에 쓴다.
"""
import collections
import csv
import hashlib
import os
import re
import sys

G = sys.argv[1]
OUT = '출품/시연/제적-기준-한-표/꾸러미'
P = re.compile(r'폐기(?!물)|(?<![경국])제적(?!\s*(?:위원|인원|과반|회원))')  # 시험.md 9절에서 고친 식
B = re.compile(r'자료|장서|도서(?!관)')
N = re.compile(r'(?:100|１００|일?백)\s*분의\s*(\d+(?:\.\d+)?|[일이삼사오육칠팔구십]+)|(\d+(?:\.\d+)?)\s*(?:퍼센트|프로|%|％)')
H = re.compile(r'초과|넘|이내|이하|범위|한도|미만|까지')
IN = re.compile(r'수집|구입|수입|입수|증가|신규|확충')
OWN = re.compile(r'장서|소장|보유|자료|도서(?!관)')
JO = re.compile(r'^[#\s]*(제\s*\d+\s*조(?:의\s*\d+)?)\s*[(（]([^)）]*)[)）](.*)$')
HAN = {c: i + 1 for i, c in enumerate('일이삼사오육칠팔구')}


def body(path):
    t = open(path, encoding='utf-8-sig').read()
    if t.startswith('---'):
        t = t.split('\n---', 1)[1]
    return re.split(r'(?m)^#+\s*부칙', t, maxsplit=1)[0]


def articles(t):
    out = []
    for line in t.split('\n'):
        m = JO.match(line)
        if m:
            out.append([re.sub(r'\s', '', m[1]), m[2].strip(), m[3]])
        elif out and not re.match(r'^#+\s', line):
            out[-1][2] += '\n' + line
    for a in out:
        a[2] = re.sub(r'\s+', ' ', re.sub(r'\[[^\]]*\]', '', re.sub(r'<[^>]*>', '', a[2]))).strip()
    return out


def limits(arts):
    """[(값, 분모)] — 폐기말과 숫자가 한 문장에 있고 숫자 뒤 40자 안에 한도말."""
    got = []
    for _, _, b in arts:
        for s in re.split(r'(?<=다\.)|(?=[①-⑳])', b):
            if not P.search(s):
                continue
            prev = 0
            for m in N.finditer(s):
                if H.search(s[m.end():m.end() + 40]):
                    before = s[max(prev, m.start() - 40):m.start()]
                    v = m[1] or m[2]
                    v = str(HAN.get(v, v))
                    got.append((v, '들인책' if IN.search(before) else '장서' if OWN.search(before) else '안적음'))
                prev = m.end()
    return got


def main():
    rows = [r for r in csv.DictReader(open(f'{G}/data/ordinance/index.csv', encoding='utf-8-sig')) if r['종류'] in ('조례', '규칙')]
    named, target, missing = [], [], []
    for r in rows:
        nm = re.sub(r'\s', '', r['자치법규명'])
        if not re.search('도서관|문고', nm) or '폐기물' in nm:
            continue
        named.append(r)
        p = f"{G}/data/ordinance/text/{r['경로']}.md"
        if not os.path.exists(p):
            missing.append(r['경로'])
            continue
        r['전문'] = body(p)
        r['조'] = [a for a in articles(r['전문']) if P.search(a[1] + ' ' + a[2]) and B.search(a[1] + ' ' + a[2])]
        r['열쇠'] = hashlib.sha256(('P114-20261223|' + r['원천주소']).encode()).hexdigest()
        if r['조']:
            target.append(r)
        elif P.search(r['전문']):
            r['놓침'] = 1
    target.sort(key=lambda r: r['경로'])
    for i, r in enumerate(target, 1):
        r['번호'] = f'L{i:03d}'
    kind = lambda rs: dict(collections.Counter(r['종류'] for r in rs))
    print('이름으로 추림', len(named), kind(named), '| 본문 파일 없음', len(missing))
    print('대상(폐기 조 있음)', len(target), kind(target), '| 폐기말은 있으나 폐기 조 아님', sum(1 for r in named if r.get('놓침')))
    print('폐기 조', sum(len(r['조']) for r in target), '글자', sum(len(a[2]) for r in target for a in r['조']), '| 전문 글자', sum(len(r['전문']) for r in target))
    sample = []
    for k, n in (('조례', 80), ('규칙', 40)):
        sample += sorted((r for r in target if r['종류'] == k), key=lambda r: r['열쇠'])[:n]
    print('표본', len(sample), kind(sample))

    os.makedirs(OUT, exist_ok=True)
    cols = ['번호', '광역', '기초', '종류', '자치법규명', '시행일자', '폐기조', '원천주소', '경로']
    for name, rs in (('대상-목록.csv', target), ('표본-목록.csv', sorted(sample, key=lambda r: r['번호']))):
        with open(f'{OUT}/{name}', 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.writer(f)
            w.writerow(cols)
            for r in rs:
                w.writerow([r['번호'], r['광역'], r['기초'], r['종류'], r['자치법규명'], r['시행일자'], ' '.join(a[0] for a in r['조']), r['원천주소'], r['경로']])
    with open(f'{OUT}/정답용-조문.md', 'w', encoding='utf-8') as f:
        f.write('# 정답 만드는 이에게 — 표본 법규의 폐기 조 전부\n\n그냥 시킨 AI 에게는 이 파일과 `표본-목록.csv` 를 주지 않는다. 읽는 법은 `읽기규칙.md`.\n원천: 국가법령정보센터 자치법규(gov-lib-data data/ordinance, 수집 2026-12-21). 개정 표시는 지웠다.\n')
        for r in sorted(sample, key=lambda r: r['번호']):
            f.write(f"\n## {r['번호']} {r['자치법규명']}\n{r['원천주소']}\n")
            for a in r['조']:
                f.write(f"\n**{a[0]}({a[1]})** {a[2]}\n")
    with open(f'{OUT}/답안지-빈칸.csv', 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['번호', '①한도', '②분모', '③위법조항', '④승인', '⑤사유', '⑥처리', '근거조', '사람이볼것'])
        w.writerows([r['번호']] + [''] * 8 for r in target)
    if '--전문' in sys.argv:
        d = sys.argv[sys.argv.index('--전문') + 1]
        os.makedirs(d, exist_ok=True)
        for r in target:
            open(f"{d}/{r['번호']}.md", 'w', encoding='utf-8').write(f"# {r['자치법규명']}\n{r['원천주소']}\n{r['전문']}")

    def tally(rs, label):
        c, base, has = collections.Counter(), collections.Counter(), 0
        for r in rs:
            g = limits(r['조'])
            if g:
                has += 1
                c['·'.join(sorted({v for v, _ in g}))] += 1
                base['·'.join(sorted({b for _, b in g}))] += 1
        print(label, '법규', len(rs), '숫자 있음', has, f'{has / len(rs):.1%}', '값', c.most_common(), '분모', base.most_common(),
              '최빈', f'{c.most_common(1)[0][1] / has:.1%}')
    tally(target, '전체')
    tally([r for r in target if r['종류'] == '조례'], '조례')
    tally([r for r in target if r['종류'] == '규칙'], '규칙')
    tally(sample, '표본')
    if '--보기' in sys.argv:
        for r in target:
            g = limits(r['조'])
            alln = [m[0] for a in r['조'] for m in N.finditer(a[2])]
            if (g and {v for v, _ in g} != {'7'}) or (alln and not g):
                print(r['번호'], r['자치법규명'], g, alln, '||', ' / '.join(a[2][max(0, m.start() - 60):m.end() + 40] for a in r['조'] for m in N.finditer(a[2])))


main()
