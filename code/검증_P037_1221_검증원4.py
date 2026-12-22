"""검증원 4 — P037 주장용: git 이력에서 주장 문장이 언제 바뀌었는지·원천 공개 여부를 읽기만 한다."""
import subprocess,yaml,sys
g=lambda *a:subprocess.run(['git','-c','core.quotepath=off',*a],capture_output=True,text=True).stdout
def at(c):
    d={}
    for f in g('ls-tree','-r','--name-only',c,'lab/claims').split('\n'):
        if f.endswith('.yaml'):
            for x in yaml.safe_load(g('show',c+':'+f)) or []: d[x['id']]=x
    return d
if __name__=='__main__':
    cs=g('log','--reverse','--format=%h %ad','--date=format:%m-%d_%H:%M','cba9f5f','--','lab/claims').split('\n')[:-1]
    ids=sys.argv[1:];prev={}
    for l in cs:
        h,t=l.split();d=at(h)
        for i in ids:
            if i in d:
                k=(d[i]['주장'],d[i].get('상태'),d[i].get('메모'))
                if prev.get(i)!=k:
                    p=prev.get(i);print('==',i,h,t,k[1],'문장바뀜' if p is None or p[0]!=k[0] else '문장같음')
                    if p is None or p[0]!=k[0]: print('  주장:',k[0])
                    print('  메모:',k[2]);prev[i]=k
    # --- gpt 글 33편을 읽고 판정표를 열기 전에 손으로 나눈 쌍 (s 같음 d 다름 f 정의 a 접근; * = v1.1 에서 같음)
    B=[('12-21a','C001-03 s C003-03 s C008-03 d C010-09 s C014-06 s C017-07 d C023-01 d C028-01 s C028-02 d C032-02 s C032-01 a'),
       ('12-21b','C010-12 f C014-11 f C017-10 f C017-11 s C017-12 s C023-12 s C023-13 s C023-14 f C023-15 f C023-16 s C023-17 f C023-18 d C028-01 s C028-02 f C032-03 f C032-04 f C032-05 f'),
       ('0102','C014-11 s C014-13 f C014-15 s C014-16 s C017-10 f C017-13 f C017-14 f* C017-15 d C023-14 d C023-15 s C023-17 s C023-18 f C028-02 f C028-03 d C032-03 f* C032-04 s C032-05 s C032-06 a* C036-01 s '+' '.join(f'C036-0{k} f' for k in range(2,8))),
       ('0505','C010-12 f C010-16 s C014-13 s '+' '.join(f'C014-{k} s' for k in (18,19,21,22,23,24,25,26))+' C014-27 f C014-28 f '+' '.join(f'C033-0{k} s' for k in range(1,9))+' C033-09 d C035-01 s C035-03 a* C035-04 f C035-05 s C035-06 d C035-07 d C035-08 s '+' '.join(f'C037-0{k} s' for k in range(1,5))+' '+' '.join(f'C038-{k} s' for k in ('02','04','05','06','07','08','15','16','17'))+' C038-09 f C038-10 f C038-11 f')]
    from collections import Counter
    P=[(b,*x) for b,t in B for x in zip(t.split()[::2],t.split()[1::2])]
    cnt=lambda L:(lambda c:[c[k] for k in 'sdfa'])(Counter(L))
    def fl(P,v11=False):
        a={};z={}
        for b,i,v in P:
            v='s' if v11 and '*' in v else v[0]
            a.setdefault(i,v);z[i]=v
        return a,z
    for nm,Q in(('12-21',P[:28]),('전체',P)):
        a,z=fl(Q);print(nm,'쌍',len(Q),cnt([x[2][0] for x in Q]),'주장',len(a),'첫',cnt(a.values()),'마지막',cnt(z.values()))
    a,_=fl(P[:28]);print('공개 24',cnt(v for i,v in a.items() if i not in('C008-03','C032-01')))
    for b in('0102','0505'): print(b,cnt([x[2][0] for x in P if x[0]==b]))
    print('v1.1 쌍',sum(x[2][0]=='s' or '*' in x[2] for x in P),'첫',cnt(fl(P,True)[0].values()))
    sub={'C010-12':'C010-16','C017-07':'C033-02'}   # claims 메모의 대체 id (다른 대체 id C008-05·06, C017-09, C023-06 은 gpt 판정 없음)
    late=[x for x in P if x[0] in('0102','0505')]
    for k in 'fd':
        r={i:next((v for b,j,v in late if j==sub.get(i,i)),None) for i,v in a.items() if v==k}
        print('재검증',k,r)
    import csv
    t={(r['gpt글'],r['주장id']):r for r in csv.DictReader(open('lab/board/P037/gpt판정_표_v2_1222_05.csv',encoding='utf-8-sig'))}
    m={'같음':'s','다름':'d','확인못함-정의':'f','확인못함-접근':'a'}
    T=Counter((r['주장id'],m[r['판정갈래']]) for r in t.values() if r['판정갈래'] in m)
    M=Counter((i,v[0]) for _,i,v in P);print('표에만',T-M,'내 쪽에만',M-T)
