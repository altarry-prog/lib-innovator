"""P003: 시설 by_sigungu 와 인구(주민등록) 이름 연결 점검. 인자: gov-lib-data 의 data 폴더 경로, 인구 파일명"""
import csv,sys,collections
D=sys.argv[1]; POPF=sys.argv[2]
def rd(p): return list(csv.DictReader(open(p,encoding='utf-8-sig')))
pop=rd(f'{D}/population/{POPF}')
def unit(r):  # 일반시 아래 구 행은 뺀다(시 합계 행이 따로 있음)
    n=r['시군구']; return not (' ' in n and n.split(' ')[0].endswith('시'))
pk={(r['시도'],r['시군구']) for r in pop if unit(r)}
print('인구 단위 수',len(pk),'(전체 행',len(pop),')')
for d in ['chongram-lib','chongram-museum','chongram-gallery','chongram-arts-hall','chongram-culture-center','chongram-culture-house','localdata-performance_halls','localdata-museums_and_art_galleries','localdata-local_culture_centers','localdata-movie_theaters']:
    rows=rd(f'{D}/{d}/by_sigungu.csv'); un=[(r['시도'],r['시군구'],r['값']) for r in rows if (r['시도'],r['시군구']) not in pk]
    print(d,'행',len(rows),'안 붙음',len(un),'시설수 합',sum(int(r['값']) for r in rows),'안 붙은 시설수',sum(int(x[2]) for x in un)); print('  ',un[:12])
