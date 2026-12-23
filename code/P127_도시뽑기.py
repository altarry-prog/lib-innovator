"""P127 물음 모을 도시 차례. 누리집 주소가 있는 시군구 ∩ 도서관 자치법규에 '대출'이 나오는 시군구, 부천 뺌, 씨앗 127."""
import csv, random, sys
from pathlib import Path
뿌리 = Path(__file__).resolve().parent.parent
자료 = Path(sys.argv[1] if len(sys.argv) > 1 else 뿌리.parent / 'gov-lib-data')
def 합침(g): return '전남광주통합특별시' if g in ('전라남도', '광주광역시') else g
법 = {(r['광역(합친 이름)'], r['기초']) for r in csv.DictReader(open(뿌리/'출품/시연/도서관-규칙-답하기/시군구-명단.csv', encoding='utf-8-sig'))
     if int(r['대출이 든 볼 문서 수']) > 0}
집 = {}
for r in csv.DictReader(open(자료/'data/reading-rooms/list.csv', encoding='utf-8-sig')):
    u = r['siteUrlAddr'].strip()
    if '.' in u: 집.setdefault((합침(r['ctpvNm']), r['sggNm']), u)
틀 = sorted(k for k in 집 if k in 법 and k[1] != '부천시')
차례 = random.Random(127).sample(틀, len(틀))
if __name__ == '__main__':
    print('누리집 있는 시군구', len(집), '틀', len(틀))
    for i, k in enumerate(차례, 1): print(i, *k, 집[k])
