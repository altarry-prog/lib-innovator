#!/usr/bin/env python3
"""P003·P008·P017 주장 독립 재검증 (Opus, 2026-12-21 21시 바퀴).

쓰는 법:
  python3 code/검증_P003_P008_P017_2121.py <gov-lib-data> [culture-research] [gov-ax-lab]

비공개 저장소(culture-research, gov-ax-lab)는 건수·일치 수만 찍는다(제목·행을 찍지 않음).
공개 자료(gov-lib-data)의 공개 목록 제목은 필요할 때만 찍는다.
"""
import os as _os  # 자료 저장소들이 있는 폴더: 환경변수 LAB_DATA, 없으면 이 저장소 옆(형제 폴더)
LAB_DATA = _os.environ.get('LAB_DATA') or _os.path.abspath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '..', '..'))
import csv, glob, json, os, re, sys
from collections import Counter, defaultdict

GLD = sys.argv[1] if len(sys.argv) > 1 else _os.path.join(LAB_DATA, 'gov-lib-data')
CR = sys.argv[2] if len(sys.argv) > 2 else None
GAX = sys.argv[3] if len(sys.argv) > 3 else None
D = os.path.join(GLD, 'data')


def rd(p):
    with open(p, encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


# ---------- 인구: 229 단위(일반시의 구 행 제외) ----------
PROV = {  # 원천 시도 이름 → 짧은 키(옛·새 이름 모두)
    '서울특별시': '서울', '부산광역시': '부산', '대구광역시': '대구', '인천광역시': '인천',
    '광주광역시': '광주', '대전광역시': '대전', '울산광역시': '울산', '세종특별자치시': '세종',
    '경기도': '경기', '강원도': '강원', '강원특별자치도': '강원', '충청북도': '충북', '충청남도': '충남',
    '전라북도': '전북', '전북특별자치도': '전북', '전라남도': '전남', '경상북도': '경북',
    '경상남도': '경남', '제주특별자치도': '제주',
    '전남광주통합특별시': '광주전남',  # 인허가 주소에 나오는 새 이름(2026)
}
# 인천 2026 개편 새 구(영종·제물포·서해·검단구)는 2025-12 인구 단위와 맞출 수 없어 뺀다(못 붙인 줄로 셈).
METRO = {'서울', '부산', '대구', '인천', '광주', '대전', '울산'}


def load_pop(ym):
    rows = rd(os.path.join(D, 'population', f'by_sigungu_{ym}.csv'))
    units = {}
    for r in rows:
        sg = r['시군구'].strip()
        if ' ' in sg:  # 일반시의 구 → 시 행에 이미 포함
            continue
        units[(PROV[r['시도']], sg)] = int(r['totNmprCnt'])
    return rows, units


def unit_of(addr, units):
    """주소 → (시도키, 시군구). 일반시의 구는 시로 묶는다. 못 찾으면 None."""
    if not addr:
        return None
    t = addr.split()
    if not t or t[0] not in PROV:
        return None
    p = PROV[t[0]]
    if p == '광주전남':  # 2026 통합 새 이름: 광주 자치구는 광주, 나머지는 전남
        p = '광주' if len(t) > 1 and ('광주', t[1]) in units else '전남'
    if p == '세종':
        return (p, '')
    if len(t) < 2:
        return None
    k = (p, t[1])
    return k if k in units else None


def bldg(addr):
    """도로명주소에서 쉼표·여는 괄호 앞(건물번호까지)."""
    return re.split(r'[,(]', addr)[0].strip()


def pct_rank(vals):
    """중간순위 백분위: (아래 개수 + 동률 개수/2) / N × 100."""
    v = list(vals.values())
    n = len(v)
    return {k: (sum(1 for y in v if y < x) + 0.5 * sum(1 for y in v if y == x)) / n * 100 for k, x in vals.items()}


def rank_desc(d, key):
    s = sorted(d, key=lambda k: -d[k])
    return s.index(key) + 1


def main():
    out = {}
    print('### 인구 202512')
    rows, units = load_pop('202512')
    bc = {r['시군구']: int(r['totNmprCnt']) for r in rows if r['시도'] == '경기도' and r['시군구'].startswith('부천시')}
    print('단위 수', len(units), '합', sum(units.values()), '부천', bc)
    gg = {k[1]: v for k, v in units.items() if k[0] == '경기'}
    print('경기 시군', len(gg), '합', sum(gg.values()), '부천 순위', rank_desc(gg, '부천시'),
          sorted(gg.items(), key=lambda x: -x[1])[:6])
    b = [r for r in rows if r['시군구'] == '부천시'][0]
    kids = sum(int(b[c]) for c in ['male0AgeNmprCnt', 'feml0AgeNmprCnt', 'male10AgeNmprCnt', 'feml10AgeNmprCnt'])
    print('부천 0~19', kids, int(b['male0AgeNmprCnt']) + int(b['feml0AgeNmprCnt']),
          int(b['male10AgeNmprCnt']) + int(b['feml10AgeNmprCnt']))
    # 비교군: 도 소속 '시', 50만 이상 100만 미만
    grp = [k for k, v in units.items() if k[0] not in METRO | {'세종'} and k[1].endswith('시') and 500000 <= v < 1000000]
    print('비교군', len(grp), sorted(k[1] for k in grp))

    # ---------- 시설 6종 ----------
    counts = {}   # 종류 → {unit: n}
    places = {}   # 장소 수(인허가는 건물 주소 기준)
    unmatched = Counter()
    for name, sub, af in [('도서관', 'chongram-lib', 'instAddr'), ('박물관', 'chongram-museum', 'instAddr'),
                          ('미술관', 'chongram-gallery', 'instAddr'), ('문예회관', 'chongram-arts-hall', 'instAddr')]:
        c = Counter()
        for r in rd(os.path.join(D, sub, 'list.csv')):
            u = unit_of(r[af], units)
            if u:
                c[u] += 1
            else:
                unmatched[name] += 1
        counts[name] = c
        places[name] = c
    lic = {}
    for name, sub in [('공연장', 'localdata-performance_halls'), ('영화상영관', 'localdata-movie_theaters')]:
        L = rd(os.path.join(D, sub, 'list.csv'))
        meta = json.load(open(os.path.join(D, sub, 'meta.json'), encoding='utf-8'))
        st = Counter((r['SALS_STTS_NM'], r['DTL_SALS_STTS_NM']) for r in L)
        c, pa, pb = Counter(), defaultdict(set), defaultdict(set)
        for r in L:
            if r['DTL_SALS_STTS_NM'] != '영업중':
                continue
            addr = r['ROAD_NM_ADDR'] or r['LOTNO_ADDR']
            u = unit_of(addr, units)
            if not u:
                unmatched[name] += 1
                continue
            c[u] += 1
            pa[u].add(addr.strip())
            pb[u].add(bldg(addr))
        counts[name] = c
        places[name] = Counter({u: len(s) for u, s in pb.items()})
        bu = ('경기', '부천시')
        allb = [r for r in L if unit_of(r['ROAD_NM_ADDR'] or r['LOTNO_ADDR'], units) == bu]
        lic[name] = dict(수집일=meta['수집일'], 부천전체=len(allb),
                         부천상태=dict(Counter(r['DTL_SALS_STTS_NM'] for r in allb)),
                         부천영업=c[bu], 도로명주소=len(pa[bu]), 건물=len(pb[bu]),
                         영업정상_대분류=sum(1 for r in allb if r['SALS_STTS_NM'] == '영업/정상'))
        print(name, '수집일', meta['수집일'], '상태 조합 수', len(st))
    print('주소 못 붙인 줄', dict(unmatched))
    print('부천 인허가', json.dumps(lic, ensure_ascii=False))
    out['lic'] = lic

    def index_table(cnts, kinds, popu):
        per = {k: {u: cnts[k].get(u, 0) / popu[u] * 1e5 for u in popu} for k in kinds}
        pr = {k: pct_rank(per[k]) for k in kinds}
        idx = {u: sum(pr[k][u] for k in kinds) / len(kinds) for u in popu}
        return per, idx

    K6 = ['도서관', '박물관', '미술관', '문예회관', '공연장', '영화상영관']
    K5 = K6[:5]
    bu = ('경기', '부천시')
    for label, cnts in [('인허가 건수 기준', counts), ('장소(건물 주소) 기준', places)]:
        per, idx6 = index_table(cnts, K6, units)
        _, idx5 = index_table(cnts, K5, units)
        g6 = {u: idx6[u] for u in grp}
        g5 = {u: idx5[u] for u in grp}
        print(f'## {label}')
        for k in K6:
            gk = {u: per[k][u] for u in grp}
            print(f'  {k}: 부천 {cnts[k].get(bu,0)}개, 10만당 {per[k][bu]:.4f}, 비교군 {rank_desc(gk, bu)}위')
        print(f'  idx6 부천 {idx6[bu]:.2f} 비교군 {rank_desc(g6, bu)}위 / 전국 {rank_desc(idx6, bu)}위')
        print(f'  idx5 부천 {idx5[bu]:.2f} 비교군 {rank_desc(g5, bu)}위')
        print('  idx6 비교군 순', [(u[1], round(v, 1)) for u, v in sorted(g6.items(), key=lambda x: -x[1])])
    # 도서관: 2023 인구 민감도
    _, u23 = load_pop('202312')
    lib = counts['도서관']
    g = {u: lib.get(u, 0) / units[u] * 1e5 for u in grp}
    g23 = {u: lib.get(u, 0) / u23[u] * 1e5 for u in grp}
    print('도서관 부천', lib[bu], f'{g[bu]:.4f}', rank_desc(g, bu), '위 / 2023인구', f'{g23[bu]:.4f}', rank_desc(g23, bu), '위')
    # 총람 행·기관
    L = rd(os.path.join(D, 'chongram-lib', 'list.csv'))
    bl = [r for r in L if '경기도 부천시' in r['instAddr']]
    print('총람 전국', len(L), '경기', sum(r['sggCd'].startswith('41') for r in L), '서울',
          sum(r['sggCd'].startswith('11') for r in L), '부천 줄', len(bl), '기관ID', len({r['instId'] for r in bl}),
          '중복ID', [k for k, v in Counter(r['instId'] for r in bl).items() if v > 1])

    # ---------- 조례 ----------
    O = rd(os.path.join(D, 'ordinance', 'index.csv'))
    ob = [r for r in O if r['기초'] == '부천시']
    print('부천 자치법규', len(ob), dict(Counter(r['종류'] for r in ob)))
    for r in ob:
        print('  ', r['종류'], r['자치법규명'], r['공포일자'], r['제개정구분'])

    # ---------- P008 작은도서관 공지 ----------
    S = rd(os.path.join(D, 'web_boards', 'slibrary-notice', 'list.csv'))
    kw = ['동아리', '자원봉사', '봉사자', '서포터', '독서회', '발대']
    hit = [r for r in S if any(k in r['제목'] for k in kw)]
    print('작은도서관 공지', len(S), '키워드 글', len(hit), {k: sum(k in r['제목'] for r in S) for k in kw})
    for r in hit:
        print('  ', r['날짜'], r['제목'][:70])

    # ---------- P008 정책연구 목록 ----------
    P = rd(os.path.join(D, 'research', 'prism.csv'))
    kws = ['독서동아리', '서포터', '자원봉사']
    print('prism 과제', len(P), '과제번호 고유', len({r['과제번호'] for r in P}),
          {k: sum(k in r['과제명'] for r in P) for k in kws})
    for k in ['독서동아리', '서포터']:
        for r in P:
            if k in r['과제명']:
                print('  공개', k, r['과제번호'], r['발주기관'], r['발행연도'], r['과제명'][:60])
    if CR:
        C = rd(os.path.join(CR, 'index.csv'))
        cid = {r['과제번호'] for r in C}
        pid = {r['과제번호'] for r in P}
        print('비공개 목록 줄', len(C), '과제번호 고유', len(cid),
              {k: sum(k in r['과제명'] for r in C) for k in kws})
        print('  공개∩비공개', len(pid & cid), '공개에만', len(pid - cid), '비공개에만', len(cid - pid))
        for k in kws:
            a = {r['과제번호'] for r in P if k in r['과제명']}
            b = {r['과제번호'] for r in C if k in r['과제명']}
            print(f'  {k}: 공개 {len(a)} 비공개 {len(b)} 겹침 {len(a & b)} 공개에만 {len(a - b)} 비공개에만 {len(b - a)}'
                  f' | 공개 해당 과제가 비공개 목록에 있음 {len(a & cid)}/{len(a)}, 비공개 해당이 공개 목록에 있음 {len(b & pid)}/{len(b)}')
        # 제목 단어 '도서관'과 함께 쓰인 서포터·자원봉사 (건수만)
        print('  비공개 목록: 도서관+서포터', sum('도서관' in r['과제명'] and '서포터' in r['과제명'] for r in C),
              '도서관+자원봉사', sum('도서관' in r['과제명'] and '자원봉사' in r['과제명'] for r in C))
        # 비공개 목록의 본문 텍스트에서 서포터즈 언급(건수만)
        n = 0
        for f in glob.glob(os.path.join(CR, 'text', '*.md')):
            try:
                t = open(f, encoding='utf-8', errors='ignore').read()
            except Exception:
                continue
            if '도서관' in t and '서포터즈' in t:
                n += 1
        print('  비공개 본문 중 도서관·서포터즈 둘 다 언급한 파일 수', n)

    # ---------- P008 gov-ax-lab web-watch (건수만) ----------
    if GAX:
        ww = os.path.join(GAX, 'evidence', 'web-watch')
        for label, pat in [('부천시립+부천공립작은', r'^## (부천시립도서관 공지사항|부천시 공립작은도서관 공지)'),
                           ('부천시립(공지+프로그램)+부천공립작은', r'^## (부천시립도서관|부천시 공립작은도서관)'),
                           ('위+작은도서관 누리집', r'^## (부천시립도서관|부천시 공립작은도서관|작은도서관 누리집)')]:
            for win in [('2026-11-19', '2026-12-18'), ('0000', '9999')]:
                seen = {}
                for f in sorted(glob.glob(os.path.join(ww, 'kr-*.md'))):
                    on = False
                    for l in open(f, encoding='utf-8'):
                        if l.startswith('## '):
                            on = bool(re.match(pat, l))
                            continue
                        if on and l.startswith('| 20'):
                            p = [x.strip() for x in l.split('|')]
                            m = re.match(r'\[(.*)\]\((.*)\)', p[2])
                            t, u = (m.group(1), m.group(2)) if m else (p[2], p[2])
                            if win[0] <= p[1] <= win[1]:
                                seen[u] = t
                ts = list(seen.values())
                print(f'web-watch {label} {win}: {len(ts)} | 자원봉사 {sum("자원봉사" in t for t in ts)}'
                      f' 동아리 {sum("동아리" in t for t in ts)} 서포터 {sum("서포터" in t for t in ts)}')


if __name__ == '__main__':
    main()
