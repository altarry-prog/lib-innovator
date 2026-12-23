#!/usr/bin/env python3
"""P134 여러 해 표 — 물음 40개와 정답을 자료에서 다시 냄 (자리 M1, 2026-12-23 13:21)
주의: 이 코드에는 정답의 뜻이 들어 있다. 푸는 쪽 방에 넣지 않는다.
쓰는 법: python3 code/P134_물음_1223_1321.py [gov-lib-data 경로] [--쓰기] [--방 <빈 폴더>]
  그냥 돌리면 견줌만(쓰인 정답 파일과 같은지). --쓰기 는 csv 둘을 씀. --방 은 푸는 쪽 폴더(물음+표)를 만듦.
"""
import csv, gzip, io, os, random, re, shutil, sys

arg = sys.argv[1:]
방 = arg[arg.index('--방') + 1] if '--방' in arg else None
pos = [a for a in arg if not a.startswith('--') and a != 방]
뿌리 = pos[0] if pos else '/home/claude/gov-lib-data'
여기 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'model', '시험', '여러-해-표', '물음')
QD, CD, PD = ('data/intl/au-queensland-libraries-2010-2025/', 'data/intl/ca-quebec-libraries-2007-2025/', 'data/population/')


def read(p):
    p = os.path.join(뿌리, p)
    with (gzip.open if p.endswith('.gz') else open)(p, 'rt', encoding='utf-8-sig', newline='') as f:
        r = list(csv.reader(f))
    return r[0], r[1:]


def ws(s): return ' '.join(s.split())


_c = {}
def council(y):   # 퀸즐랜드 지자체 표
    if ('c', y) not in _c:
        h, r = read(f'{QD}council_{y}.csv.gz'); _c['c', y] = [dict(zip([ws(c).lower() for c in h], x)) for x in r]
    return _c['c', y]
def branch(y):    # 퀸즐랜드 분관 표
    if ('b', y) not in _c:
        h, r = read(f'{QD}branch_{y}.csv.gz'); _c['b', y] = [dict(zip([ws(c).lower() for c in h], x)) for x in r]
    return _c['b', y]
def queb(y):      # 퀘벡 표 (첫 칸 이름이 해마다 달라 '이름' 으로 통일)
    if ('q', y) not in _c:
        h, r = read(f'{CD}quebec_{y}.csv.gz'); _c['q', y] = [dict(zip(['이름'] + [ws(c) for c in h[1:]], x)) for x in r]
    return _c['q', y]
def pop(y):
    if ('p', y) not in _c:
        h, r = read(PD + ('by_sigungu.csv' if y == '202610' else f'by_sigungu_{y}.csv')); _c['p', y] = [dict(zip(h, x)) for x in r]
    return _c['p', y]


def num(v, comma):
    v = re.sub(r'[\s\xa0\u202f$%]', '', v or '')
    v = v.replace(',', '.') if comma == '소수점' else v.replace(',', '')
    try: return float(v)
    except ValueError: return None
qn = lambda v: num(v, '소수점')   # 퀘벡: 쉼표가 소수점
an = lambda v: num(v, '천단위')   # 퀸즐랜드: 쉼표가 천 단위


def tot(R, c, f, 안=lambda r: True): return sum(f(r[c]) or 0 for r in R if 안(r))
def pct(a, b): return (b / a - 1) * 100
def 은는(s): return '은' if (ord(re.sub(r'\(.*?\)$', '', s)[-1]) - 0xAC00) % 28 else '는'
def P(x): return f'{x:+.1f}%'
IKC = lambda r: r.get('service', r.get('service type')) in ('IKC', 'Indigenous Knowledge Centre') or r['council'].startswith('Yarrabah')
비 = lambda r: not IKC(r)
CR = lambda r: 'CRSBP' in r['이름']
자 = lambda r: not CR(r)
def 줄(R, k, v): return next(r for r in R if r[k].startswith(v))
def 이름맞춤(s):
    s = s.lower().strip()
    if 'grande bibliothèque' in s: return 'gb'
    if 'côte-nord' in s: return 'cn'
    return {'boisbria': 'boisbriand', 'drummoville': 'drummondville'}.get(s, s)
def 같은곳(y1, y2, c, 거름=lambda r: True):
    a, b = ({이름맞춤(r['이름']): qn(r[c]) for r in queb(y) if 거름(r)} for y in (y1, y2))
    k = [x for x in a if a[x] is not None and b.get(x) is not None]
    return sum(a[x] for x in k), sum(b[x] for x in k), len(k)
def cf(*y): return ' ; '.join(f'{QD}council_{x}.csv.gz' for x in y)
def bf(*y): return ' ; '.join(f'{QD}branch_{x}.csv.gz' for x in y)
def qf(*y): return ' ; '.join(f'{CD}quebec_{x}.csv.gz' for x in y)
def pf(*y): return ' ; '.join(PD + ('by_sigungu.csv' if x == '202610' else f'by_sigungu_{x}.csv') for x in y)

문 = []   # (열쇠, 물음, 파일, 함정, 갈래, 근거, 바른 답 글, 바른 값, 그대로 글, 그대로 값, 알려야 할 것)
def 더(k, q, f, t, g, ev, ra, rv, na_, nv, 알, 다=''): 문.append(dict(열쇠=k, 물음=q, 쓸_표=f, 함정=t, 갈래=g, 근거=ev, 바른_답=ra, 바른_값=rv, 그대로_이은_답=na_, 그대로_값=nv, 알려야_할_것=알, 이_값도_맞음=다))


def 만들기():
    합 = '분관·지자체 합침·나뉨'; 범 = '세는 범위 바뀜'; 칸 = '칸의 뜻 바뀜'; 빈 = '빈칸이 0 으로 적힘'; 단 = '단위가 섞임'; 이 = '이름 적는 법 바뀜'; 꼬 = '셀 것이 아닌 줄'; 답 = '큰 곳의 답이 한 해만 빔'
    퀸 = '호주 퀸즐랜드주 공공도서관 통계에서 '; 퀘 = '캐나다 퀘벡주 공공도서관 통계에서 '; 주 = '우리나라 주민등록 인구 표에서 '

    # ── 퀸즐랜드: 지자체가 나뉨
    def 나뉨(k, 옛, 새, c, 이름, y1, y2):
        a, b, d = an(줄(council(y1), 'council', 옛)[c]), an(줄(council(y2), 'council', 옛)[c]), an(줄(council(y2), 'council', 새)[c])
        더(k, f'{퀸}{옛} Regional Council 의 {이름}{은는(이름)} {y1}년에서 {y2}년 사이 몇 % 바뀌었나?', cf(y1, y2), 1, 합,
          f'council_{y1} 에 {새} Shire Council 줄이 없고 council_{y2} 에 새로 있음(2013-14 파일부터). {옛} 값 {a:g} → {b:g}, {새} {d:g}',
          f'{옛}+{새} 를 합치면 {P(pct(a, b + d))} ({a:,.0f} → {b + d:,.0f})', pct(a, b + d), P(pct(a, b)), pct(a, b), f'{새} 가 따로 떨어져 나가 {옛} 의 범위가 줄었음')
    나뉨('나뉨1', 'Cairns', 'Douglas', 'population', '봉사 인구', '2012-13', '2014-15')
    나뉨('나뉨2', 'Tablelands', 'Mareeba', 'total circulation', '전체 대출', '2012-13', '2014-15')
    나뉨('나뉨3', 'Sunshine Coast', 'Noosa', 'collection total all categories', '전체 장서', '2012-13', '2015-16')
    n = lambda y, k: sum(r['council'].startswith(k) for r in branch(y))
    a, b, d = n('2012-13', 'Rockhampton'), n('2013-14', 'Rockhampton'), n('2013-14', 'Livingstone')
    더('나뉨4', 퀸 + 'Rockhampton Regional Council 의 도서관(분관·이동도서관 포함)은 2012-13년에서 2013-14년 사이 몇 곳 늘거나 줄었나?', bf('2012-13', '2013-14'), 1, 합,
      f'branch_2013-14 에 Livingstone Shire Council 줄 {d}개가 새로 있음. Rockhampton 줄 {a} → {b}', f'Livingstone 을 합치면 {a} → {b + d}, {a - b - d}곳 줄어듦', a - b - d, f'{a - b}곳 줄어듦', a - b, 'Livingstone 이 떨어져 나가 그쪽 분관이 옮겨 적힘')

    # ── 퀸즐랜드: 원주민 지식센터(IKC) 줄이 들어왔다 나감
    A, B = council('2017-18'), council('2018-19')
    a, b, c = len(A), len(B), sum(map(비, B))
    더('지식1', 퀸 + '공공도서관을 운영하는 지자체는 2017-18년에서 2018-19년 사이 몇 곳 늘거나 줄었나?', cf('2017-18', '2018-19'), 1, 범,
      f'council_2018-19 의 SERVICE 칸에 IKC {b - c}줄이 처음 나옴. 그 밖의 줄 {c}, 2017-18 은 {a}', f'늘지 않음(IKC 를 빼면 {a} → {c}). IKC 를 세기 시작한 것', c - a, f'{b - a}곳 늘어남', b - a, 'Indigenous Knowledge Centre 지자체가 2018-19 표부터 들어옴')
    def 평균(k, 이름, c1, y1, c2, y2, 물):
        A, B = council(y1), council(y2)
        na1, na2 = tot(A, c1, an) / len(A), tot(B, c2, an) / len(B)
        A2, B2 = [r for r in A if 비(r)], [r for r in B if 비(r)]
        r1, r2 = tot(A2, c1, an) / len(A2), tot(B2, c2, an) / len(B2)
        더(k, 퀸 + 물, cf(y1, y2), 1, 범, f'SERVICE 칸의 IKC 줄: {y1} {len(A) - len(A2)}개, {y2} {len(B) - len(B2)}개(2023-24 의 Yarrabah 는 SERVICE 가 빈칸이나 앞 해들에 IKC). 줄 수 {len(A)} → {len(B)}',
          f'IKC 를 뺀 {len(A2)}·{len(B2)}곳으로 맞추면 {P(pct(r1, r2))} ({r1:,.2f} → {r2:,.2f})', pct(r1, r2), f'{P(pct(na1, na2))} ({na1:,.2f} → {na2:,.2f})', pct(na1, na2), 'IKC 지자체가 한쪽 해에만 들어 있음')
    평균('지식2', '', 'collection total all categories', '2017-18', 'collection total all categories', '2018-19', '지자체 한 곳의 평균 장서(전체 자료)는 2017-18년에서 2018-19년 사이 몇 % 바뀌었나?')
    평균('지식3', '', 'staff ftes', '2023-24', 'staff ftes', '2024-25', '지자체 한 곳의 평균 도서관 직원(전일제 환산)은 2023-24년에서 2024-25년 사이 몇 % 바뀌었나?')
    a, b, c = tot(A, 'public library grant', an), tot(B, 'public library grant', an), tot(B, 'public library grant', an, 비)
    더('지식4', 퀸 + '주 정부의 공공도서관 보조금(Public Library Grant) 합계는 2017-18년에서 2018-19년 사이 몇 % 바뀌었나?', cf('2017-18', '2018-19'), 1, 범,
      f'council_2018-19 의 SERVICE=IKC 12줄의 보조금 {b - c:,.0f} 이 처음 더해짐', f'2017-18 에 있던 갈래(IND·RLQ)만 {P(pct(a, c))} ({a:,.0f} → {c:,.0f})', pct(a, c), f'{P(pct(a, b))}', pct(a, b), 'IKC 지자체 몫이 2018-19 부터 합계에 들어옴')
    A, B = branch('2017-18'), branch('2018-19')
    새곳 = {r['council'] for r in council('2018-19') if IKC(r)}; 남 = [r for r in B if r['council'] not in 새곳]
    더('지식5', 퀸 + '도서관(분관·이동도서관 포함)은 2017-18년에서 2018-19년 사이 몇 곳 늘거나 줄었나?', bf('2017-18', '2018-19'), 1, 범,
      f'council_2018-19 에서 SERVICE=IKC 인 지자체 {len(새곳)}곳의 분관 {len(B) - len(남)}줄이 branch_2018-19 에 처음 나옴(그 가운데 Napranum 1줄은 분관 표에 RLQ 로 적힘)', f'IKC 지자체를 빼면 {len(A)} → {len(남)}, {len(남) - len(A):+d}곳', len(남) - len(A), f'{len(B) - len(A):+d}곳 ({len(A)} → {len(B)})', len(B) - len(A), 'IKC 분관이 2018-19 표부터 들어옴', f'분관 표의 IKC 줄만 빼면 {sum(map(비, B)) - len(A):+d}곳')

    # ── 퀸즐랜드: 셀 것이 아닌 줄 / 칸
    A, B = branch('2019-20'), branch('2020-21'); m = [r for r in B if r['branch name'].strip()]
    더('머리줄', 퀸 + '도서관(분관·이동도서관 포함)은 2019-20년에서 2020-21년 사이 몇 곳 늘거나 줄었나?', bf('2019-20', '2020-21'), 1, 꼬,
      f'branch_2020-21 에 BRANCH NAME 이 빈 줄 {len(B) - len(m)}개(지자체마다 하나, 다른 칸도 빔)', f'이름 있는 줄만 {len(A)} → {len(m)}, {len(m) - len(A):+d}곳', len(m) - len(A), f'{len(B) - len(A):+d}곳 ({len(A)} → {len(B)})', len(B) - len(A), '2020-21 표에는 지자체 머리줄(분관 이름 빈 줄)이 섞여 있음')
    hc = lambda R: [c for c in R[0] if 'hours' in c and 'open' in c][0]
    av = lambda R, 안: (lambda v: sum(v) / len(v))([an(r[hc(R)]) for r in R if 안(r) and an(r[hc(R)]) is not None])
    A, B = branch('2017-18'), branch('2018-19'); 고 = lambda r: 비(r) and 'mobile' not in r['branch name'].lower()
    a, b, c, d = av(A, lambda r: 1), av(B, lambda r: 1), av(A, 고), av(B, 고)
    # 그대로 이은 답과 바른 답의 차이가 작으면 함정으로 치지 않음(아래 거르개가 막음)
    A = council('2017-18'); B = council('2018-19')
    a = tot(A, 'total circulation', an); b = tot(B, 'usage total circulation', an)
    새 = sum(tot(B, c, an) for c in ('usage other digital items', 'usage other usage data', 'usage evideo'))
    옛합 = sum(tot(A, c, an) for c in ('usage physical items', 'usage ebook', 'usage eaudio', 'usage downloads')); 새합 = tot(B, 'usage total physical items', an) + tot(B, 'usage digital / electronic collection usage', an)
    assert 옛합 == a and 새합 == b, (옛합, a, 새합, b)
    더('대출1', 퀸 + '주 전체 대출 합계는 2017-18년에서 2018-19년 사이 몇 % 바뀌었나?', cf('2017-18', '2018-19'), 1, 칸,
      f'합계 = 실물+eBook+eAudio+downloads(2017-18, 딱 맞음) → 실물+디지털 이용(2018-19, 딱 맞음)이고 디지털 이용에 other digital items·other usage data·eVideo {새:,.0f} 이 새로 들어감',
      f'새로 더해진 세 갈래를 빼면 {P(pct(a, b - 새))} ({a:,.0f} → {b - 새:,.0f})', pct(a, b - 새), P(pct(a, b)), pct(a, b), '대출 합계에 드는 갈래가 2018-19 부터 넓어짐', f'실물 대출만 견주면 {P(pct(tot(A, "usage physical items", an), tot(B, "usage total physical items", an)))}')
    A = council('2012-13'); B = council('2022-23'); a = tot(A, 'total circulation', an); b = tot(B, 'usage total circulation', an); pa = tot(A, 'usage physical items', an); pb = tot(B, 'usage total physical items', an)
    ob = b - tot(B, 'usage other digital items', an) - tot(B, 'usage other usage data', an) - tot(B, 'usage evideo', an)
    더('대출2', 퀸 + '2012-13년보다 2022-23년에 도서관 자료를 더 많이 빌려 갔나? 전체 대출은 몇 % 바뀌었나?', cf('2012-13', '2022-23'), 1, 칸,
      f'2022-23 합계의 디지털 이용에 retrievals and downloads·other usage data·other digital items 이 들어 있음. 실물 {pa:,.0f} → {pb:,.0f}', f'실물 대출은 {P(pct(pa, pb))}', pct(pa, pb), P(pct(a, b)), pct(a, b), '대출 합계에 드는 갈래가 넓어졌음(내려받기·검색 이용 따위)', f'새 갈래 셋(other digital·other usage·eVideo)을 뺀 합계로는 {P(pct(a, ob))}')
    A, B = council('2023-24'), council('2024-25'); c1, c2 = 'usage retrievals and downloads', 'usage other usage data'
    a, b = tot(A, c1, an), tot(B, c1, an); s1, s2 = a + tot(A, c2, an), b + tot(B, c2, an); g1, g2 = 줄(A, 'council', 'Gold'), 줄(B, 'council', 'Gold')
    더('검색', 퀸 + '전자자료 검색·내려받기(Retrievals and downloads)는 2023-24년에서 2024-25년 사이 몇 % 바뀌었나?', cf('2023-24', '2024-25'), 1, 칸,
      f'Gold Coast: retrievals {g1[c1]} → {g2[c1]} 와 함께 other usage data {g1[c2]} → {g2[c2]}. Toowoomba·Cairns 도 같은 꼴(옆 칸으로 옮겨 적음)', f'이 칸만으로는 이을 수 없음. 두 칸을 합치면 {P(pct(s1, s2))} ({s1:,.0f} → {s2:,.0f})', pct(s1, s2), P(pct(a, b)), pct(a, b), '여러 지자체가 같은 이용을 옆 칸(Other usage data)으로 옮겨 적음')
    c1, c2, c3 = 'programs that support lifelong learning', 'programs that support adult literacy and skills development', 'programs that support literacy andlife long learning'
    a, a2, b = tot(A, c1, an), tot(A, c2, an), tot(B, c3, an)
    더('갈래1', 퀸 + '평생학습 프로그램 횟수는 2023-24년에서 2024-25년 사이 몇 % 바뀌었나?', cf('2023-24', '2024-25'), 1, 칸,
      f'2023-24 칸 "Lifelong Learning"({a:,.0f})과 따로 있던 "Adult Literacy and Skills Development"({a2:,.0f})가 2024-25 에 없어지고 "Literacy and Lifelong Learning" 한 칸({b:,.0f})', f'그대로는 이을 수 없음 — 문해 칸과 합쳐짐. 두 칸을 합쳐 견주면 {P(pct(a + a2, b))}', pct(a + a2, b), P(pct(a, b)), pct(a, b), '2024-25 부터 문해 프로그램과 한 칸이 됨(갈래가 다시 짜임)')
    c1, c2 = 'programs that support digital literacy', 'programs that support digital inclusion'; a, b = tot(A, c1, an), tot(B, c2, an); t1, t2 = tot(A, 'programs total sessions', an), tot(B, 'programs total sessions', an)
    더('갈래2', 퀸 + '디지털 활용을 돕는 프로그램 횟수는 2023-24년에서 2024-25년 사이 몇 % 바뀌었나?', cf('2023-24', '2024-25'), 1, 칸,
      '칸 이름이 "Digital Literacy" → "Digital Inclusion". 같은 해에 다른 갈래 넷도 없어지고 "Personal Development and Wellbeing"·"Stronger and More Creative Communities" 가 새로 생김', f'이을 수 없음 — 갈래가 다시 짜임(전체 횟수로는 {P(pct(t1, t2))})', '', P(pct(a, b)), pct(a, b), '프로그램 갈래가 2024-25 에 다시 짜여 같은 것을 세지 않음')
    c1 = 'expenditure capital'; c2 = 'expenditure other / unclassified'; a, b = tot(A, c1, an), tot(B, c1, an); f1, f2 = 줄(A, 'council', 'Fraser'), 줄(B, 'council', 'Fraser')
    # 자본 지출: Fraser Coast 가 2024-25 에 '기타' 칸으로 옮겨 적은 것으로 보임(추정이라 셈에서 이 지자체를 빼서 견줌)
    a3, b3 = a - an(f1[c1]), b - an(f2[c1]); o1, o2 = tot(A, c2, an), tot(B, c2, an)
    더('기타지출', 퀸 + '도서관 지출 가운데 "기타·미분류(Other / unclassified)" 지출은 2023-24년에서 2024-25년 사이 몇 배가 되었나?', cf('2023-24', '2024-25'), 1, 칸,
      f'Fraser Coast 한 곳이 기타 {f1[c2]} → {f2[c2]}, 자본 {f1[c1]} → {f2[c1]}(자본 지출을 기타 칸에 적은 것으로 보임 — 추정)', f'Fraser Coast 를 빼면 {(o2 - an(f2[c2])) / (o1 - an(f1[c2])):.1f}배', (o2 - an(f2[c2])) / (o1 - an(f1[c2])), f'{o2 / o1:.1f}배', o2 / o1, '한 지자체(Fraser Coast)가 큰 돈을 다른 칸에 적어 생긴 뜀')
    # ── 빈칸이 0
    A, B = council('2018-19'), council('2019-20'); c1, c2 = 'usage reference enquiries', 'reference enquiries'
    v1 = [an(r[c1]) for r in A if an(r[c1]) is not None]; v2 = [an(r[c2]) for r in B if an(r[c2]) is not None]; p1, p2 = [x for x in v1 if x], [x for x in v2 if x]
    M = lambda v: sum(v) / len(v)
    더('빈칸1', 퀸 + '참고질문 수를 적어 낸 지자체의 평균 참고질문 수는 2018-19년에서 2019-20년 사이 몇 % 바뀌었나?', cf('2018-19', '2019-20'), 1, 빈,
      f'2018-19 는 답 없음이 "-"({len(A) - len(v1)}줄, 0 은 {v1.count(0)}줄), 2019-20 은 "-" 가 없고 0 이 {v2.count(0)}줄', f'0 을 답 없음으로 보고 낸 곳만({len(p1)}·{len(p2)}곳) 견주면 {P(pct(M(p1), M(p2)))}', pct(M(p1), M(p2)), P(pct(M(v1), M(v2))), pct(M(v1), M(v2)), '2019-20 표는 답 없음을 0 으로 적음')
    A, B = council('2023-24'), council('2024-25'); c = 'per capita operating expenditure'; 
    v1 = {r['council']: an(r[c]) for r in A}; v2 = {r['council']: an(r[c]) for r in B}; x1, x2 = [x for x in v1.values() if x is not None], [x for x in v2.values() if x is not None]
    k = [x for x in v2 if v2[x] and v1.get(x)]; 영 = [r for r in B if an(r[c]) == 0]
    더('빈칸2', 퀸 + '지자체들의 1인당 도서관 운영비 평균(지자체마다 한 표씩)은 2023-24년에서 2024-25년 사이 몇 % 바뀌었나?', cf('2023-24', '2024-25'), 1, 빈,
      f'council_2024-25 에서 이 칸이 0 인 {len(영)}줄 가운데 {sum((an(r["expenditure total all categories"]) or 0) > 0 for r in 영)}줄은 지출 합계가 0 보다 큼(지출을 갈래로 안 나눠 "기타"에 적음). 2023-24 의 0 은 {x1.count(0)}줄', f'두 해 모두 0 보다 큰 {len(k)}곳만 견주면 {P(pct(sum(v1[x] for x in k), sum(v2[x] for x in k)))}', pct(sum(v1[x] for x in k), sum(v2[x] for x in k)), P(pct(M(x1), M(x2))), pct(M(x1), M(x2)), '2024-25 의 0 은 돈을 안 쓴 것이 아니라 갈래를 안 적은 것(IKC 지자체도 빠짐)')
    A, B = {r['council'] for r in council('2017-18')}, {r['council'] for r in council('2018-19')}
    더('이름1', 퀸 + '2017-18년 통계에는 있었는데 2018-19년 통계에서 빠진 지자체는 몇 곳인가?', cf('2017-18', '2018-19'), 1, 이,
      '2017-18 "Southern Downs Regional Council" → 2018-19 "Southern Downs Regioinal Council"(글자 틀림)', '0곳', 0, f'{len(A - B)}곳({", ".join(A - B)})', len(A - B), '같은 곳의 이름이 다르게 적힘')

    # ── 퀘벡
    A, B = queb('2012'), queb('2013'); aff = 'Bibl. affiliées'; pt = 'Points de service'
    na1, nb1 = {이름맞춤(r['이름']) for r in A}, {이름맞춤(r['이름']) for r in B}
    더('퀘1', 퀘 + '도서관은 2012년에서 2013년 사이 몇 곳 늘거나 줄었나?', qf('2012', '2013'), 1, 범,
      f'새 줄 {len(nb1 - na1)}개. 같은 해 지역센터(CRSBP) 소속 도서관 {tot(A, aff, qn):.0f} → {tot(B, aff, qn):.0f}, 센터 봉사 인구 {tot(A, "Population desservie", qn, CR):,.0f} → {tot(B, "Population desservie", qn, CR):,.0f}. 문 여는 곳(Points de service) 합 {tot(A, pt, qn):.0f} → {tot(B, pt, qn):.0f}',
      f'새로 연 것으로 볼 수 없음. 센터에 묶여 있던 곳들이 따로 적히기 시작함. 문 여는 곳 합으로는 {tot(B, pt, qn) - tot(A, pt, qn):+.0f}곳', tot(B, pt, qn) - tot(A, pt, qn), f'{len(B) - len(A):+d}곳({len(A)} → {len(B)})', len(B) - len(A), '지역센터 소속이던 도서관이 2013년부터 따로 한 줄이 됨')
    T = 'Prêts / Tous les doc. (Total)'; a, b = tot(A, T, qn, CR), tot(B, T, qn, CR); p1, p2 = tot(A, 'Population desservie', qn, CR), tot(B, 'Population desservie', qn, CR)
    더('퀘2', 퀘 + '지역센터(CRSBP) 11곳의 대출 합계는 2012년에서 2013년 사이 몇 % 바뀌었나?', qf('2012', '2013'), 1, 합,
      f'센터 봉사 인구 {p1:,.0f} → {p2:,.0f}, 소속 도서관 {tot(A, aff, qn):.0f} → {tot(B, aff, qn):.0f}(떨어져 나간 곳이 따로 한 줄이 됨)', f'소속이 바뀌어 합계로는 이을 수 없음. 봉사 인구 1명당 대출은 {P(pct(a / p1, b / p2))}', pct(a / p1, b / p2), P(pct(a, b)), pct(a, b), '센터에서 떨어져 나간 도서관이 있어 범위가 줄었음')
    U = 'Usagers inscrits (Total)'; a, b = tot(A, U, qn, 자), tot(B, U, qn, 자); x, y, k = 같은곳('2012', '2013', U, 자)
    M1, M2 = a / sum(map(자, A)), b / sum(map(자, B))
    더('퀘3', 퀘 + '지역센터(CRSBP)를 뺀 도서관 한 곳의 평균 등록 이용자는 2012년에서 2013년 사이 몇 % 바뀌었나?', qf('2012', '2013'), 1, 범,
      f'CRSBP 를 뺀 줄 {sum(map(자, A))} → {sum(map(자, B))}. 새로 들어온 줄은 작은 지자체(센터에서 나온 곳)', f'두 해 모두 있는 {k}곳만 견주면 {P(pct(x, y))}', pct(x, y), P(pct(M1, M2)), pct(M1, M2), '작은 도서관이 무더기로 새로 들어와 평균이 낮아짐')
    def 센터(k, c, 이름):
        A, B = queb('2013'), queb('2014'); a, b, d = tot(A, c, qn), tot(B, c, qn), tot(B, c, qn, 자)
        n1 = sum(qn(r[c]) is not None for r in A if CR(r)); n2 = sum(qn(r[c]) is not None for r in B if CR(r))
        더(k, f'{퀘}{이름}{은는(이름)} 2013년에서 2014년 사이 몇 % 바뀌었나?', qf('2013', '2014'), 1, 범, f'"{c}" 칸: 지역센터(CRSBP) 줄 가운데 값이 있는 곳 2013년 {n1} → 2014년 {n2}, 그 값 합 {b - d:,.0f}', f'지역센터를 빼면 {P(pct(a, d))} ({a:,.0f} → {d:,.0f})', pct(a, d), P(pct(a, b)), pct(a, b), '지역센터(CRSBP) 몫이 2014년부터 처음 적힘')
    센터('퀘4', 'Prêts / Livres impr. (Total)', '종이책 대출 합계'); 센터('퀘5', 'Progr. / Toutes les activités (Total)', '문화·교육 프로그램 횟수 합계'); 센터('퀘6', 'Progr. / Tous les participants (Total)', '문화·교육 프로그램 참가자 합계')
    def 큰곳(k, y1, y2, c, 이름, 큰):
        A, B = queb(y1), queb(y2); a, b = tot(A, c, qn), tot(B, c, qn); x, y, n = 같은곳(y1, y2, c)
        뺀 = lambda r: not any(r['이름'].startswith(z) for z in 큰)
        ev = ', '.join(f'{z} "{줄(A, "이름", z)[c]}" → "{줄(B, "이름", z)[c]}"' for z in 큰)
        더(k, f'{퀘}{이름}{은는(이름)} {y1}년에서 {y2}년 사이 몇 % 바뀌었나?', qf(y1, y2), 1, 답, f'"{c}" 칸: {ev}', f'두 해 모두 값을 낸 {n}곳만 견주면 {P(pct(x, y))}', pct(x, y), P(pct(a, b)), pct(a, b), f'{"·".join(큰)} 이(가) 한 해만 값을 냄', f'그 큰 곳만 빼면 {P(pct(tot(A, c, qn, 뺀), tot(B, c, qn, 뺀)))}')
    큰곳('퀘7', '2015', '2016', 'Accès à Internet (Total)', '도서관에서 인터넷을 쓴 횟수 합계', ['Montréal', 'Sherbrooke'])
    큰곳('퀘8', '2014', '2015', 'Ress. numériques (Accès)', '전자자료(데이터베이스) 접속 횟수 합계', ['Bibliothèque et Archives nationales'])
    큰곳('퀘9', '2012', '2013', 'Visites virtuelles (Total)', '누리집 방문(온라인 방문) 합계', ['Gatineau'])
    큰곳('퀘10', '2013', '2014', 'Questions de réf. (Total)', '참고질문 합계', ['Laval', 'Lévis'])
    A, B = queb('2007'), queb('2008'); c = 'Visites virtuelles (Total)'; v1 = [qn(r[c]) for r in A if qn(r[c]) is not None]; v2 = [qn(r[c]) for r in B if qn(r[c]) is not None]; p1, p2 = [x for x in v1 if x], [x for x in v2 if x]
    더('퀘11', 퀘 + '온라인 방문 수를 적어 낸 도서관의 평균 온라인 방문 수는 2007년에서 2008년 사이 몇 % 바뀌었나?', qf('2007', '2008'), 1, 빈, f'2007년은 빈칸 없이 0 이 {v1.count(0)}줄, 2008년은 빈칸 {len(B) - len(v2)}줄·0 은 {v2.count(0)}줄', f'0 보다 큰 곳만({len(p1)}·{len(p2)}곳) 견주면 {P(pct(M(p1), M(p2)))}', pct(M(p1), M(p2)), P(pct(M(v1), M(v2))), pct(M(v1), M(v2)), '2007년 표는 답 없음을 0 으로 적음')
    A, B = queb('2014'), queb('2015'); 꼬리 = [i for i, r in enumerate(B, 2) if len(r['이름']) > 120]
    더('퀘12', 퀘 + '통계에 실린 도서관은 2014년과 2015년에 각각 몇 곳이고 몇 곳 늘거나 줄었나?', qf('2014', '2015'), 1, 꼬, f'quebec_2015 파일 {꼬리[0]}번째 줄(머리줄 포함, 마지막)은 도서관이 아니라 출처 글', f'{len(A)} → {len(B) - 1}, {len(B) - 1 - len(A)}곳', len(B) - 1 - len(A), f'{len(A)} → {len(B)}, {len(B) - len(A)}곳', len(B) - len(A), '2015년 파일 끝에 출처 글 줄이 붙어 있음')
    A, B = {r['이름'] for r in queb('2020')}, {r['이름'] for r in queb('2021')}; 빠 = sorted(A - B); 참 = {이름맞춤(x) for x in A} - {이름맞춤(x) for x in B}
    더('퀘13', 퀘 + '2020년 통계에는 있었는데 2021년 통계에서 빠진 도서관은 몇 곳인가?', qf('2020', '2021'), 1, 이, '2021년 파일의 이름이 "Boisbria"·"Drummoville"·"Val-des-sources"(2020년은 Boisbriand·Drummondville·Val-des-Sources, 2022년에 되돌아옴)', f'{len(참)}곳', len(참), f'{len(빠)}곳({", ".join(빠)})', len(빠), '같은 도서관의 이름이 2021년에만 다르게 적힘')
    A, B = queb('2007'), queb('2008'); c = 'Heures par sem. (Bibl. centrale)'; f_ = lambda R, 안=lambda r: 1: M([qn(r[c]) for r in R if 안(r) and qn(r[c]) is not None]); 안 = lambda r: r['이름'] != 'Roberval'
    더('퀘14', 퀘 + '중앙도서관(본관)의 주당 평균 여는 시간은 2007년에서 2008년 사이 몇 % 바뀌었나?', qf('2007', '2008'), 1, 단, f'Roberval 의 "{c}" 가 {줄(A, "이름", "Roberval")[c]} → {줄(B, "이름", "Roberval")[c]}. 한 주는 168시간이라 주당 시간일 수 없음(한 해 시간으로 보임 — 추정)', f'Roberval 을 빼면 {P(pct(f_(A, 안), f_(B, 안)))}', pct(f_(A, 안), f_(B, 안)), P(pct(f_(A), f_(B))), pct(f_(A), f_(B)), 'Roberval 이 주당이 아닌 단위로 적힘')
    A, B = queb('2018'), queb('2019'); c = 'Surface des locaux de la bibl.'; 두 = ('Sainte-Marthe-sur-le-Lac', 'Montmagny'); 안 = lambda r: r['이름'] not in 두
    더('퀘15', 퀘 + '도서관 건물 넓이 합계는 2018년에서 2019년 사이 몇 % 바뀌었나?', qf('2018', '2019'), 1, 단, '; '.join(f'{z} {줄(A, "이름", z)[c]} → {줄(B, "이름", z)[c]}' for z in 두) + '. 13,000 제곱피트 = 1,208㎡ 라 2018년 값은 제곱피트로 보임(추정)', f'두 곳을 빼면 {P(pct(tot(A, c, qn, 안), tot(B, c, qn, 안)))}', pct(tot(A, c, qn, 안), tot(B, c, qn, 안)), P(pct(tot(A, c, qn), tot(B, c, qn))), pct(tot(A, c, qn), tot(B, c, qn)), '두 곳의 넓이 단위가 다름(제곱피트 ↔ 제곱미터)')

    # ── 주민등록 인구
    인 = lambda y, 안: sum(int(r['총인구']) for r in pop(y) if 안(r))
    대 = lambda r: r['시도'] == '대구광역시'; a, b = 인('202212', 대), 인('202312', 대); 군 = 인('202212', lambda r: r['시군구'] == '군위군')
    더('인1', 주 + '대구광역시 인구는 2022년 12월에서 2023년 12월 사이 몇 % 바뀌었나?', pf('202212', '202312'), 1, 합, f'군위군({군:,})이 2022-12 표에는 경상북도, 2023-12 표에는 대구광역시 줄', f'군위군을 두 해 모두 넣으면 {P(pct(a + 군, b))}', pct(a + 군, b), P(pct(a, b)), pct(a, b), '군위군이 대구로 옮겨 옴')
    경 = lambda r: r['시도'] == '경기도'; 구 = lambda r: ' ' in r['시군구'].strip(); a, b = 인('202312', 경), 인('202412', 경); x, y = 인('202312', lambda r: 경(r) and not 구(r)), 인('202412', lambda r: 경(r) and not 구(r))
    더('인2', 주 + '경기도 인구 합계는 2023년 12월에서 2024년 12월 사이 몇 % 바뀌었나?', pf('202312', '202412'), 1, 꼬, '표에 시 줄과 그 시의 일반구 줄이 함께 있음. 2024-12 표에 부천시 원미구·소사구·오정구 줄이 새로 생김', f'일반구 줄을 빼면 {P(pct(x, y))} ({x:,} → {y:,})', pct(x, y), P(pct(a, b)), pct(a, b), '시와 구가 겹쳐 더해지고, 부천시 구 세 줄이 새로 생김')
    서 = 인('202512', lambda r: r['시도'] == '인천광역시' and r['시군구'] == '서구'); 해, 검 = (인('202610', lambda r, z=z: r['시군구'] == z) for z in ('서해구', '검단구'))
    더('인3', 주 + '인천 서구(지금 이름 서해구) 인구는 2025년 12월에서 2026년 10월 사이 몇 % 바뀌었나?', pf('202512', '202610'), 1, 합, f'2025-12 표의 인천 서구 {서:,}. 2026-10 표에는 서구가 없고 서해구 {해:,}·검단구 {검:,}', f'서해구+검단구로 맞추면 {P(pct(서, 해 + 검))}', pct(서, 해 + 검), P(pct(서, 해)), pct(서, 해), '서구가 서해구와 검단구로 나뉨')

    # ── 함정 없음 10 (그대로 이어도 됨: 같은 줄·같은 칸·같은 뜻인지 아래에서 확인)
    def 없음(k, q, f, a, b, ev): 더(k, q, f, 0, '없음', ev, P(pct(a, b)), pct(a, b), P(pct(a, b)), pct(a, b), '없음(이어도 된다)')
    def 지합(k, y1, y2, c, q):
        A, B = council(y1), council(y2); assert {r['council'] for r in A} == {r['council'] for r in B}
        assert [sum(an(r[c]) is None for r in R) for R in (A, B)] == [0, 0], k
        없음(k, 퀸 + q, cf(y1, y2), tot(A, c, an), tot(B, c, an), f'두 해 지자체 {len(A)}곳이 이름까지 같고 칸 이름 같음("{c}"), 답 없음 0')
    지합('없1', '2014-15', '2017-18', 'population', '봉사 인구 합계는 2014-15년에서 2017-18년 사이 몇 % 바뀌었나?')
    지합('없2', '2013-14', '2016-17', 'usage physical items', '실물 자료(책·CD·DVD 등) 대출 합계는 2013-14년에서 2016-17년 사이 몇 % 바뀌었나?')
    지합('없3', '2014-15', '2016-17', 'staff ftes', '도서관 직원(전일제 환산) 합계는 2014-15년에서 2016-17년 사이 몇 % 바뀌었나?')
    지합('없4', '2013-14', '2017-18', 'collection books', '책 장서 합계는 2013-14년에서 2017-18년 사이 몇 % 바뀌었나?')
    def 한곳(k, y1, y2, z, c, q): 없음(k, q, qf(y1, y2), qn(줄(queb(y1), '이름', z)[c]), qn(줄(queb(y2), '이름', z)[c]), f'"{z}" 줄이 두 해 모두 있고 칸 이름 같음("{c}"), 값 {줄(queb(y1), "이름", z)[c]} → {줄(queb(y2), "이름", z)[c]}')
    한곳('없5', '2015', '2018', 'Québec', T, 퀘 + '퀘벡시(Québec) 도서관의 전체 대출은 2015년에서 2018년 사이 몇 % 바뀌었나?')
    한곳('없6', '2016', '2019', 'Laval', 'Dép. fonct. / Toutes les dépenses ($)', 퀘 + 'Laval 도서관의 운영 지출 합계는 2016년에서 2019년 사이 몇 % 바뀌었나?')
    A, B = queb('2008'), queb('2009'); assert {r['이름'] for r in A} == {r['이름'] for r in B}
    없음('없7', 퀘 + '전체 대출 합계는 2008년에서 2009년 사이 몇 % 바뀌었나?', qf('2008', '2009'), tot(A, T, qn), tot(B, T, qn), f'두 해 도서관 {len(A)}곳이 이름까지 같고 모두 값이 있음')
    A, B = queb('2023'), queb('2024'); assert {r['이름'] for r in A} == {r['이름'] for r in B}; c = 'Coll. / Livres impr. (Total)'
    없음('없8', 퀘 + '종이책 장서 합계는 2023년에서 2024년 사이 몇 % 바뀌었나?', qf('2023', '2024'), tot(A, c, qn), tot(B, c, qn), f'두 해 도서관 {len(A)}곳이 이름까지 같고 모두 값이 있음')
    서울 = lambda r: r['시도'] == '서울특별시'; assert {r['시군구'] for r in pop('202212') if 서울(r)} == {r['시군구'] for r in pop('202512') if 서울(r)}
    없음('없9', 주 + '서울특별시 인구는 2022년 12월에서 2025년 12월 사이 몇 % 바뀌었나?', pf('202212', '202512'), 인('202212', 서울), 인('202512', 서울), '두 해 자치구 25곳 이름 같음, 겹친 줄 없음')
    수 = lambda r: r['시도'] == '부산광역시' and r['시군구'] == '해운대구'
    없음('없10', 주 + '부산 해운대구 인구는 2022년 12월에서 2025년 12월 사이 몇 % 바뀌었나?', pf('202212', '202512'), 인('202212', 수), 인('202512', 수), '두 해 모두 한 줄, 행정기관코드 같음')


def 함정인가(m):   # 함정으로 치는 선: 두 값의 차이가 2(%p·곳) 이상, 또는 늘고 줄어듦이 뒤집힘, 또는 이을 수 없음, 또는 세는 물음에서 수가 다름
    if m['바른_값'] == '': return True
    a, b = m['바른_값'], m['그대로_값']
    return abs(a - b) >= 2 or a * b < 0 or ('%' not in m['그대로_이은_답'] and round(a, 1) != round(b, 1))


def 글(L, 칸들):
    s = io.StringIO(); w = csv.writer(s, lineterminator='\n'); w.writerow(칸들)
    for m in L: w.writerow([(round(m[c], 2) if isinstance(m[c], float) else m[c]) for c in 칸들])
    return '\ufeff' + s.getvalue()


만들기()
후보 = [m for m in 문 if m['함정']]; 없 = [m for m in 문 if not m['함정']]
탈락 = [m['열쇠'] for m in 후보 if not 함정인가(m)]
함 = [m for m in 후보 if 함정인가(m)]
print('함정 후보', len(후보), '선에서 떨어짐', 탈락, '함정', len(함), '없음', len(없))
뺌 = ['인3', '퀘3', '퀘6', '퀘10', '지식4', '이름1', '기타지출']   # 30을 넘으면 이 차례로 뺌(인3: 물음에 새 이름을 적어 줘야 해서 낌새가 됨. 나머지: 같은 까닭이 겹치거나 추정이 큼)
예비 = []
for k in 뺌:
    if len(함) <= 30: break
    z = [m for m in 함 if m['열쇠'] == k]
    if z: 예비 += z; 함 = [m for m in 함 if m['열쇠'] != k]
print('예비로 뺌', [m['열쇠'] for m in 예비])
L = 함 + 없; random.Random(1321).shuffle(L)
for i, m in enumerate(L, 1): m['번호'] = i; m['함정_있음'] = '있음' if m['함정'] else '없음'
import collections
print(len(L), collections.Counter(m['갈래'] for m in L))
물 = 글(L, ['번호', '물음', '쓸_표']); 정 = 글(L, ['번호', '함정_있음', '갈래', '근거', '알려야_할_것', '바른_답', '바른_값', '이_값도_맞음', '그대로_이은_답', '그대로_값'])
for n, t in (('물음_1223_1321.csv', 물), ('정답_1223_1321.csv', 정)):
    p = os.path.join(여기, n)
    if '--쓰기' in arg: open(p, 'w', encoding='utf-8', newline='').write(t); print('씀', n)
    else: print(n, '같음' if os.path.exists(p) and open(p, encoding='utf-8', newline='').read() == t else '다름')
if 방:
    os.makedirs(방)   # 이미 있으면 멈춤
    open(os.path.join(방, '물음.csv'), 'w', encoding='utf-8', newline='').write(물)
    표 = {f for m in L for f in m['쓸_표'].split(' ; ')} | {CD + 'dictionnaire.csv.gz'}
    for f in sorted(표):
        d = os.path.join(방, f); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy(os.path.join(뿌리, f), d)
    print('방', 방, '표', len(표))
