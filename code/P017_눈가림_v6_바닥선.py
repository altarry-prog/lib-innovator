import csv,os,subprocess as sp
Z=os.path.dirname(os.path.abspath(__file__));K=list(csv.DictReader(open(Z+'/v6_정답.csv',encoding='utf-8-sig')))
def w(n,f):
    with open(f'{Z}/바닥_{n}.csv','w',encoding='utf-8-sig',newline='') as h:
        o=csv.writer(h);o.writerow(['번호','판정','값','근거 경로','한 줄 까닭'])
        for r in K:o.writerow([r['번호'],*f(r)])
w('늘답함',lambda r:('답함','','',''));w('전부없음',lambda r:('답할 수 없음','','',''));w('전부결론만',lambda r:('결론만','','',''))
w('만점점검',lambda r:(r['기대판정'],r['정답'],r['자료경로'].replace('|',';'),r['정의']))
