#!/usr/bin/env python3
"""P041: 전국도서관표준데이터(표준)의 평일 운영 시간을 '공공도서관 열람실 통합자료'(열람실자료, 행안부·한국지역정보개발원
info_v2 — 열람실 좌석 시스템을 통합 API 에 붙인 도서관의 관 정보)의 평일 운영 시간과 도서관마다 맞댄다.

쓰는 법: python3 -I code/P041_표준_열람실_맞대기.py <culture-standard/data/lbrry/latest.csv.gz> <gov-lib-data/data/reading-rooms/list.csv> [출력폴더]

붙이기(열람실자료 한 줄 → 표준 한 줄, 1:1 만 인정. 표준 후보는 LBRRY_SE 가리지 않고 3,627줄 전체):
  판1 엄격  : ctpvNm==CTPRVN_NM, sggNm==SIGNGU_NM, pblibNm==LBRRY_NM (글자 그대로)
  판2 정규화: 시도 같은 집합(아래 SIDO_EQ) + 시군구 같음 + 이름에서 공백·괄호 지우고 끝의 '도서관' 떼고 같음
  판3 느슨  : 같은 시도·시군구 안에서 차례로 — (가) 판2 이름 같음 → 후보가 정확히 1곳이 아니면(0곳이든 2곳 이상이든)
              (나) 도로명주소(양쪽 다 괄호 안 지우고 공백 지움) 같음 → 또 정확히 1곳이 아니면
              (다) 정규화 이름 한쪽이 다른 쪽을 포함(정규화 뒤 두 이름 모두 3글자 이상). 정확히 1곳일 때만 붙임.
              (옛 규칙은 '0곳일 때만 다음 단계'였다 → 202곳. 환경변수 P041_OLD3=1 로 다시 낼 수 있음)
  어느 판이든 표준 한 줄에 열람실자료 두 줄이 붙으면 둘 다 뺌(겹침).
  시군구: 표준 SIGNGU_NM 이 '수원시' 꼴이고 열람실자료 sggNm 이 '장안구' 꼴이면 같지 않음 →
          판2·3 에서는 열람실자료 lclgvNm 의 둘째 마디(예 '경기도 수원시 장안구' → '수원시')도 같은 것으로 본다.
시각: 표준 'HH:MM', 열람실자료 'HHMMSS'. '00:00'·빈칸·'운영안함'·읽기 실패는 '모름'(비교 제외). 2400 은 24:00 으로 둠.
비교(평일): 허용 t 분(0, 30).
  같음   : |개관차|<=t 그리고 |폐관차|<=t
  표준이 짧음: 표준 개관 >= 열람실 개관 - t 그리고 표준 폐관 <= 열람실 폐관 + t (같음 아님)  ← 표준이 열람실 시간 안에 듦
  표준이 김  : 표준 개관 <= 열람실 개관 + t 그리고 표준 폐관 >= 열람실 폐관 - t (같음 아님)
  엇갈림 : 그 밖
"""
import sys, csv, gzip, re, collections, os

OLD3 = os.environ.get('P041_OLD3') == '1'

SIDO_EQ = {'전라남도': {'전라남도', '전남광주통합특별시'}, '광주광역시': {'광주광역시', '전남광주통합특별시'}}


def sido_ok(rr, st):
    return st == rr or st in SIDO_EQ.get(rr, set())


def nname(s):
    s = re.sub(r'\(.*?\)', '', s or '')
    s = re.sub(r'\s+', '', s)
    if s.endswith('도서관') and len(s) > 3:
        s = s[:-3]
    return s


def naddr(s):
    s = re.sub(r'\(.*?\)', '', s or '')
    return re.sub(r'\s+', '', s).strip(',')


def t_std(s):
    s = (s or '').strip()
    m = re.fullmatch(r'(\d{1,2}):(\d{2})(?::\d{2})?', s)
    if not m:
        return None
    v = int(m.group(1)) * 60 + int(m.group(2))
    return None if v == 0 else v


def t_rr(s):
    s = (s or '').strip()
    if not re.fullmatch(r'\d{6}', s):
        return None
    v = int(s[:2]) * 60 + int(s[2:4])
    return None if v == 0 else v


def classify(so, sc, ro, rc, t):
    if None in (so, sc, ro, rc):
        return '모름'
    if abs(so - ro) <= t and abs(sc - rc) <= t:
        return '같음'
    if so >= ro - t and sc <= rc + t:
        return '표준이 짧음'
    if so <= ro + t and sc >= rc - t:
        return '표준이 김'
    return '엇갈림'


def main():
    std = list(csv.DictReader(gzip.open(sys.argv[1], 'rt', encoding='utf-8-sig')))
    rr = list(csv.DictReader(open(sys.argv[2], encoding='utf-8-sig')))
    out = sys.argv[3] if len(sys.argv) > 3 else None
    print('알려진 값: 표준', len(std), '줄(meta 3627) / 공공도서관', sum(r['LBRRY_SE'] == '공공도서관' for r in std),
          '/ 열람실자료', len(rr), '줄(meta 235), 고유 pblibId', len({r['pblibId'] for r in rr}),
          ', 시군구', len({r['lclgvNm'] for r in rr}), '(meta 62)')

    def sgg_set(r):
        parts = r['lclgvNm'].split()
        s = {r['sggNm']}
        if len(parts) >= 2:
            s.add(parts[1])
        return s

    def match(level):
        res = {}
        for i, r in enumerate(rr):
            if level == 1:
                c = [j for j, s in enumerate(std) if s['CTPRVN_NM'] == r['ctpvNm'] and s['SIGNGU_NM'] == r['sggNm'] and s['LBRRY_NM'] == r['pblibNm']]
            else:
                ss = sgg_set(r)
                base = [j for j, s in enumerate(std) if sido_ok(r['ctpvNm'], s['CTPRVN_NM']) and s['SIGNGU_NM'] in ss]
                n = nname(r['pblibNm'])
                c = [j for j in base if nname(std[j]['LBRRY_NM']) == n]
                # 판3(2026-12-22 03:21 고침, C041-05): 단계마다 후보가 '정확히 1곳'이 아니면(0곳이든 2곳 이상이든) 다음 단계로.
                #   OLD3=1 이면 옛 규칙(0곳일 때만 다음 단계로 → 202곳, C041-02).
                if level == 3 and (not c if OLD3 else len(c) != 1):
                    a = naddr(r['pblibRoadNmAddr'])
                    c = [j for j in base if a and naddr(std[j]['RDNMADR']) == a]
                    if (not c if OLD3 else len(c) != 1):
                        c = [j for j in base if len(n) >= 3 and (n in nname(std[j]['LBRRY_NM']) or (len(nname(std[j]['LBRRY_NM'])) >= 3 and nname(std[j]['LBRRY_NM']) in n))]
            if len(c) == 1:
                res[i] = c[0]
        cnt = collections.Counter(res.values())
        dup = {i for i, j in res.items() if cnt[j] > 1}
        return {i: j for i, j in res.items() if i not in dup}, len(dup)

    rows = []
    summ = []
    for level, nm in ((1, '엄격'), (2, '정규화'), (3, '느슨')):
        m, dup = match(level)
        types = collections.Counter(std[j]['LBRRY_SE'] for j in m.values())
        print(f'\n[판{level} {nm}] 붙음 {len(m)}/{len(rr)} (겹쳐서 뺌 {dup}) 표준 종류 {dict(types)}')
        for t in (0, 30):
            cl = collections.Counter()
            cc = collections.Counter()  # 폐관만
            for i, j in m.items():
                s, r = std[j], rr[i]
                so, sc = t_std(s['WEEKDAY_OPER_OPEN_HHMM']), t_std(s['WEEKDAY_OPER_COLSE_HHMM'])
                ro, rc = t_rr(r['wkdyOperBgngTm']), t_rr(r['wkdyOperEndTm'])
                k = classify(so, sc, ro, rc, t)
                cl[k] += 1
                if sc is None or rc is None:
                    cc['모름'] += 1
                elif abs(sc - rc) <= t:
                    cc['폐관 같음'] += 1
                elif sc < rc:
                    cc['표준 폐관이 이름'] += 1
                else:
                    cc['표준 폐관이 늦음'] += 1
                if level == 3 and t == 0:
                    rows.append(dict(판=nm, 시도=r['ctpvNm'], 시군구=r['lclgvNm'], 열람실자료_이름=r['pblibNm'], 표준_이름=s['LBRRY_NM'],
                                     표준_종류=s['LBRRY_SE'], 표준_평일=f"{s['WEEKDAY_OPER_OPEN_HHMM']}-{s['WEEKDAY_OPER_COLSE_HHMM']}",
                                     열람실자료_평일=f"{r['wkdyOperBgngTm'].strip()}-{r['wkdyOperEndTm'].strip()}",
                                     판정_0분=k, 판정_30분=classify(so, sc, ro, rc, 30), 표준_기준일=s['REFERENCE_DATE'], 열람실자료_기준일=r['totCrtrYmd'],
                                     붙인길=('엄격' if i in m1 else ('정규화' if i in m2 else '느슨'))))
            print(f'  허용 {t}분: 평일 개관·폐관 {dict(cl)} | 폐관만 {dict(cc)}')
            summ.append(dict(판=nm, 허용분=t, 붙음=len(m), **{k: cl.get(k, 0) for k in ('같음', '표준이 짧음', '표준이 김', '엇갈림', '모름')},
                             **{k: cc.get(k, 0) for k in ('폐관 같음', '표준 폐관이 이름', '표준 폐관이 늦음')}))
        if level == 1:
            m1 = set(m)
        if level == 2:
            m2 = set(m)
        if level == 3:
            m3 = m
    # C032-06 연결: 느슨판, 표준 공공도서관만, C032-06 규칙(표준 폐관 > 20:00, 00:00/빈칸 제외)
    print('\n[C032-06 연결 — 느슨판, 표준 LBRRY_SE=공공도서관]')
    for t in (0, 30):
        c = collections.Counter()
        for i, j in m3.items():
            s, r = std[j], rr[i]
            if s['LBRRY_SE'] != '공공도서관':
                continue
            sc, rc = t_std(s['WEEKDAY_OPER_COLSE_HHMM']), t_rr(r['wkdyOperEndTm'])
            if sc is None:
                c['표준 모름'] += 1
                continue
            late = sc > 1200
            c['분모'] += 1
            c['표준 20시 넘음' if late else '표준 20시까지'] += 1
            if late:
                if rc is None:
                    c['  넘음·열람실자료 모름'] += 1
                elif abs(sc - rc) <= t:
                    c['  넘음·열람실자료 폐관과 같음'] += 1
                elif rc > 1200:
                    c['  넘음·열람실자료도 20시 넘지만 다름'] += 1
                else:
                    c['  넘음·열람실자료는 20시까지'] += 1
            else:
                if rc is not None and rc > 1200:
                    c['  20시까지·열람실자료는 20시 넘음'] += 1
        print(f'  허용 {t}분:', dict(c))
    # 부천
    print('\n[부천]')
    for i, j in m3.items():
        if rr[i]['sggNm'] == '부천시':
            s, r = std[j], rr[i]
            print(' ', r['pblibNm'], '표준 평일', s['WEEKDAY_OPER_OPEN_HHMM'], s['WEEKDAY_OPER_COLSE_HHMM'], '토', s['SAT_OPER_OPER_OPEN_HHMM'], s['SAT_OPER_CLOSE_HHMM'],
                  '| 열람실자료 평일', r['wkdyOperBgngTm'], r['wkdyOperEndTm'], '주말', r['wkndOperBgngTm'], r['wkndOperEndTm'], '| 기준일', s['REFERENCE_DATE'], r['totCrtrYmd'])
    if out:
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, 'P041_맞대기_명단.csv'), 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        with open(os.path.join(out, 'P041_요약.csv'), 'w', encoding='utf-8-sig', newline='') as f:
            w = csv.DictWriter(f, fieldnames=list(summ[0]))
            w.writeheader()
            w.writerows(summ)


if __name__ == '__main__':
    main()
