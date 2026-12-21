#!/usr/bin/env python3
"""P023 — 전국 시군구 도서관 조례의 조항 유형별 보급률 vs 부천시.

사용: python3 P023_조례조항.py <gov-lib-data 경로> [출력폴더]
원천: gov-lib-data data/ordinance/index.csv·text/ (국가법령정보센터 자치법규, 수집 2026-12-21).
판정 단위: 지자체(광역+기초). 한 지자체의 '묶음' = 그 지자체의 도서관 법규(조례·시행규칙) 본문.
 - 공공묶음: 공공도서관 설치·운영 조례 + 이름에 도서관이 든 시행규칙(작은도서관·장난감도서관 등 제외)
 - 전체묶음: 이름에 도서관·독서가 든 모든 조례·규칙(장난감도서관 제외)
조항 유무는 '삭제' 아닌 조 단위(부칙 앞)에서 낱말 규칙(정규식)이 한 번이라도 맞으면 있음.
"""
import os as _os  # 자료 저장소들이 있는 폴더: 환경변수 LAB_DATA, 없으면 이 저장소 옆(형제 폴더)
LAB_DATA = _os.environ.get('LAB_DATA') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..'))
import csv, re, sys, os, json, random, collections

GLD = sys.argv[1] if len(sys.argv) > 1 else _os.path.join(LAB_DATA, 'gov-lib-data')
OUT = sys.argv[2] if len(sys.argv) > 2 else '/tmp'
ORD = os.path.join(GLD, 'data', 'ordinance')

# 조항 유형 사전 (이름, 정규식) — 규칙은 결과와 함께 기록한다
TYPES = [
 ('자원봉사·서포터즈', r'자원봉사|자원활동|서포터즈|명예사서|봉사자|도서관봉사'),
 ('독서동아리', r'독서\s?동아리|독서회|독서모임|독서\s?클럽|독서\s?소모임'),
 ('운영(개관)시간', r'(개관|운영|이용|열람)\s?시간|개관\s?및\s?폐관|개관일'),
 ('야간·심야 개관', r'야간|심야|24\s?시간|무인\s?(도서관|대출|반납)'),
 ('휴관일', r'휴관'),
 ('장서 폐기·제적', r'폐기|제적'),
 ('자료선정·장서개발', r'장서\s?개발|(자료|도서)(의)?\s?선정|자료\s?선정\s?위원회|수서|(자료|도서)(의)?\s?수집'),
 ('작은도서관 연계·지원', r'작은\s?도서관'),
 ('운영위원회', r'운영\s?위원회'),
 ('이용자 참여·의견', r'이용자.{0,12}(의견|참여|대표|만족도|모니터|협의)|(이용자|주민|시민).{0,6}(중에서|가운데).{0,10}위촉|모니터링'),
 ('상호대차·자료공유', r'상호\s?대차|책이음|책바다'),
 ('디지털·전자자료', r'전자\s?책|전자\s?도서|디지털\s?(자료|도서관|콘텐츠)|오디오북|스마트\s?도서관|비대면|온라인\s?(서비스|예약|열람)'),
 ('장애인·취약계층', r'장애인|점자|대체\s?자료|책나래|취약\s?계층|소외\s?계층|독서\s?취약'),
 ('어린이·청소년 공간', r'(어린이|유아|영유아|청소년).{0,8}(자료실|열람실|공간|전용|도서관|서비스|프로그램)'),
 ('사용료·감면', r'사용료|수수료|이용료|감면|면제'),
]
RX = [(n, re.compile(p)) for n, p in TYPES]

EXCL_PUBLIC = re.compile(r'작은\s?도서관|장난감|기증|이동도서관|사립|사람책|위탁|제적|학교마을|청사도서관|사용료|상생협력|영어도서관|문화의집|공용어|일부개정조례')
FALLBACK = []
EXCL_ALL = re.compile(r'장난감|공용어|일부개정조례')


def load_index():
    return list(csv.DictReader(open(os.path.join(ORD, 'index.csv'), encoding='utf-8-sig')))


def articles(path):
    """본문 파일 → [(조제목줄, 본문)] 삭제 조·부칙 제외."""
    try:
        t = open(path, encoding='utf-8').read()
    except FileNotFoundError:
        return None
    t = t.split('\n---\n', 1)[-1] if t.startswith('---') else t
    t = re.split(r'\n부칙\b|\n#+\s*부칙', t)[0]
    parts = re.split(r'\n(?=#{3,6}\s*제\d+조)', t)
    out = []
    for p in parts:
        m = re.match(r'#{3,6}\s*(제\d+조(?:의\d+)?)\s*(?:\(([^)]*)\))?', p)
        if not m:
            continue
        body = p
        if re.search(r'^\s*#{3,6}.*\n+\s*삭제', p) or re.search(r'\(삭제\)', p.split('\n')[0]):
            continue
        out.append((m.group(1) + ' ' + (m.group(2) or ''), body))
    if not out and len(t) > 200:   # '#####' 조 제목이 없는 형식(코드블록 등): 전문을 한 덩어리로
        out.append(('(조 구분 없음) 전문', t))
        FALLBACK.append(path)
    return out


def main():
    rows = load_index()
    # 시군구 단위: 기초 가 _본청/_교육청 이 아닌 것
    sgg = [r for r in rows if not r['기초'].startswith('_')]
    key = lambda r: (r['광역'], r['기초'])
    pools = collections.defaultdict(lambda: {'pub': [], 'all': []})
    for r in sgg:
        n = r['자치법규명']
        if not re.search(r'도서관|독서|책읽|책 읽|북스타트', n):
            continue
        if EXCL_ALL.search(n):
            continue
        pools[key(r)]['all'].append(r)
        if '도서관' in n and not EXCL_PUBLIC.search(n):
            pools[key(r)]['pub'].append(r)
    # 공공묶음은 '조례'가 하나라도 있어야 공공도서관 조례 보유 지자체
    pub_units = {k for k, v in pools.items() if any(x['종류'] == '조례' for x in v['pub'])}

    def judge(rs):
        found = {n: [] for n, _ in RX}
        for r in rs:
            p = os.path.join(ORD, 'text', r['경로'] + '.md')
            arts = articles(p)
            if arts is None:
                continue
            for head, body in arts:
                # 조 번호 줄의 <개정 …> 표시는 지운다
                b = re.sub(r'<[^>]*>', '', body)
                for n, rx in RX:
                    if rx.search(b):
                        found[n].append((r['자치법규명'], head.strip()))
        return found

    res = {}
    for k in sorted(pub_units):
        res[k] = {'pub': judge(pools[k]['pub']), 'all': judge(pools[k]['all']),
                  'n_pub': len(pools[k]['pub']), 'n_all': len(pools[k]['all'])}
    # 작은도서관 지원 조례 보유(별도 유형)
    small = {key(r) for r in sgg if '작은' in r['자치법규명'].replace(' ', '') and '도서관' in r['자치법규명'] and r['종류'] == '조례'}

    BUC = ('경기도', '부천시')
    gg_si = {k for k in pub_units if k[0] == '경기도'}
    si_all = {k for k in pub_units if k[1].endswith('시')}
    groups = {'전국': pub_units, '경기도': gg_si, '전국 일반시': si_all}
    os.makedirs(OUT, exist_ok=True)

    # 표1: 조례 수
    summ = {
        '조 구분 없이 전문으로 읽은 파일 수': len(FALLBACK),
        '시군구 도서관·독서 관련 법규(조례+규칙)': len(sgg),
        '그중 이름에 도서관·독서 등이 든 지자체 수': len(pools),
        '공공도서관 설치·운영 조례 보유 지자체': len(pub_units),
        '  경기도': len(gg_si), '  일반시(시 단위)': len(si_all),
        '부천 공공도서관 조례·규칙': [x['자치법규명'] for x in pools[BUC]['pub']],
        '부천 도서관·독서 전체': [x['자치법규명'] for x in pools[BUC]['all']],
        '작은도서관 조례 보유 지자체(전국 시군구)': len(small),
        '부천 작은도서관 조례': BUC in small,
    }
    # 표2: 유형별 보급률(공공묶음·전체묶음)
    out = []
    for n, _ in RX:
        row = {'유형': n}
        for g, units in groups.items():
            for lvl in ('pub', 'all'):
                c = sum(1 for k in units if res[k][lvl][n])
                row[f'{g}_{lvl}'] = c
            row[f'{g}_N'] = len(units)
        row['부천_공공'] = bool(res[BUC]['pub'][n]) if BUC in res else None
        row['부천_전체'] = bool(res[BUC]['all'][n]) if BUC in res else None
        row['부천_조항'] = '; '.join(sorted({f'{a} {b}' for a, b in res[BUC]['all'][n]}))[:200]
        out.append(row)
    with open(os.path.join(OUT, 'P023_유형별_보급률.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader(); w.writerows(out)
    # 지자체별 판정표
    with open(os.path.join(OUT, 'P023_지자체별_판정.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['광역', '기초', '공공조례수', '전체법규수'] + [n for n, _ in RX])
        for k in sorted(res):
            w.writerow([k[0], k[1], res[k]['n_pub'], res[k]['n_all']] + [int(bool(res[k]['pub'][n])) for n, _ in RX])
    # 무작위 표본(재현 가능: seed 23)
    random.seed(23)
    cases = [(k, n) for k in res for n, _ in RX if res[k]['pub'][n]]
    pos = random.sample(cases, 5)
    negs = [(k, n) for k in res for n, _ in RX if not res[k]['pub'][n]]
    neg = random.sample(negs, 5)
    with open(os.path.join(OUT, 'P023_표본.json'), 'w', encoding='utf-8') as f:
        json.dump({'seed': 23,
                   '있음': [{'지자체': ' '.join(k), '유형': n, '조항': res[k]['pub'][n][:3]} for k, n in pos],
                   '없음': [{'지자체': ' '.join(k), '유형': n} for k, n in neg]}, f, ensure_ascii=False, indent=1)
    json.dump(summ, open(os.path.join(OUT, 'P023_요약.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(summ, ensure_ascii=False, indent=1))
    hdr = ['유형'] + [f'{g}_{l}' for g in groups for l in ('pub', 'all')] + ['부천_공공', '부천_전체']
    for r in out:
        N = {g: r[f'{g}_N'] for g in groups}
        s = r['유형'] + ' | ' + ' | '.join(
            f"{r[f'{g}_pub']}/{N[g]}={100*r[f'{g}_pub']/N[g]:.0f}%({100*r[f'{g}_all']/N[g]:.0f}%)" for g in groups)
        print(s, '| 부천 공공', r['부천_공공'], '전체', r['부천_전체'])


if __name__ == '__main__':
    main()
