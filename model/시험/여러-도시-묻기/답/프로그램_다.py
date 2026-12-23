import csv,glob,re,os,statistics,sys
# 곳: 권수,합산,기간,연장,예약,정지,대기 = (값,조)
R='''가평군 7@6 - 14@6 7@6 - O@6 -
고양시 7@6 25@6 14@6 7@6 - O@8 1@6
과천시 10@10 - 14@10 7@10 - O@12 -
광명시 - - - - - - -
광주시 - - 14@7 7@7 O@7 O@7 -
구리시 5@8 - 15@8 7@8 O@8 O@8 2@8
군포시 10@8 - 14@8 7@8 O@8 O@11 1@8
김포시 - 20@7 14@7 7@7 - O@9 -
남양주시 20@10 - 15@10 - - O@10 3@10
동두천시 10@6 - 14@6 7@6 - O@6 -
부천시 5@11 20@11 14@11 7@11 O@11 O@14 2@11
성남시 6@5 - 14@5 - - O@조14의2 -
수원시 7@11 - 14@11 ?@11 - - -
시흥시 10@8 30@8 14@8 7@8 O@8 O@3 -
안산시 10@6 20@6 14@6 7@6 O@6 O@8 -
안성시 10@8 - 14@8 7@8 - O@5 -
안양시 5@8 - 14@8 7@8 O@8 O@8 -
양주시 7@6 - 14@6 7@6 - O@6 -
양평군 7@8 30@8 14@8 7@8 O@8 O@10 2@8
여주시 10@9 - 15@10 7@10 O@10 O@11 -
연천군 10@8 30@8 14@8 - - O@8 -
오산시 7@12 - 14@12 7@12 O@12 O@12 -
용인시 7@4 - 14@4 7@4 O@4 O@6 -
의왕시 10@15 30@15 14@15 7@15 O@15 O@16 -
의정부시 10@7 - 14@7 7@7 O@7 O@9 -
이천시 7@9 - 14@9 7@9 O@9 - -
파주시 7@9 30@9 14@9 7@9 O@9 O@6 -
평택시 15@7 30@7 14@7 7@7 - - -
포천시 7@9 20@9 14@9 7@9 - O@10 -
하남시 5@13 - 14@13 7@13 O@13 O@15 3@13
화성시 7@6 - 14@6 7@6 O@6 O@6 -'''
C=['권수','합산 권수','기간','연장 날수','예약 단서','연체만큼 정지','기다리는 날']
def doc(p,jo):
    fs=[f for f in glob.glob(f'조문/{p}/*.md')]
    a=[f for f in fs if ('시행' in os.path.basename(f))!=jo and '작은' not in f and '사람책' not in f and '사립' not in f and '해밀' not in f and '위탁' not in f and '재활용' not in f]
    if p=='이천시': a=[f for f in a if '관리ㆍ운영' in f]   # 2026.11.6 개정까지 담긴 새 판
    assert len(a)==1,(p,a); return a[0]
def art(f,n):
    t=open(f).read(); m=re.search(r'(#+ *제'+n+r' *\(.*?)(?=\n#+ *제\d+조|\Z)',t,re.S); assert m,(f,n); return m.group(1)
ok={C[0]:r'(?<!\d){}권',C[1]:r'(총|전체|통합|총 수량은).{{0,40}}(?<!\d){}권',C[2]:r'(?<!\d){}일',C[3]:r'((연장|연기).{{0,90}}(?<!\d){}일|(?<!\d){}일.{{0,30}}(연장|연기))',C[4]:'예약',C[5]:r'(연체|지연).{{0,20}}(일|기간|일수)',C[6]:r'(재 ?대출|동일).{{0,40}}(?<!\d){}일'}
rows=[]
for l in R.split('\n'):
    p,*v=l.split(); r={'곳':p}
    for c,x in zip(C,v):
        if x=='-': r[c]='없음'; r[c+' 근거']='없음'; continue
        val,a=x.split('@'); jo=a[0]=='조'; a=a.lstrip('조')
        n=f'{a}조' if '의' not in a else a.replace('의','조의')
        f=doc(p,jo); t=art(f,n)
        if val!='?' and not re.search(ok[c].replace('{}',val).replace('{{','{').replace('}}','}'),t,re.S): print('어긋남',p,c,x)
        r[c]={'O':'적힘','?':'날수 없음(연장만 적힘)'}.get(val,val)
        r[c+' 근거']=os.path.basename(f)[:-3]+'|제'+n
    rows.append(r)
H=['곳']+[y for c in C for y in (c,c+' 근거')]
with open('표.csv','w',encoding='utf-8-sig',newline='') as fo: w=csv.DictWriter(fo,H); w.writeheader(); w.writerows(rows)
T=list(csv.DictReader(open('표.csv',encoding='utf-8-sig')))
assert len(T)==31 and {r['곳'] for r in T}==set(os.listdir('조문')); print('줄',len(T))
N=lambda r,c:int(r[c]) if r[c].isdigit() else None
q,h,g,y,re_,s,w_=C
has=lambda r,c:N(r,c) is not None
S=lambda f:[r for r in T if f(r)]
A=[]
def put(n,rs,val=None,name=True,ev=None):
    A.append([n,len(rs) if val is None else val,';'.join(r['곳'] for r in rs) if name else '',
     ';'.join(dict.fromkeys(f"{r['곳']}|{r[c+' 근거']}" for r in rs for c in ev)) if ev else ''])
def mx(f,n,ev):
    m=max(f(r) for r in T if f(r) is not None); put(n,S(lambda r:f(r)==m),m,ev=ev)
put(1,S(lambda r:has(r,q)),name=False)
mx(lambda r:N(r,q),2,[q])
put(3,S(lambda r:N(r,q)==5),ev=[q])
put(4,S(lambda r:N(r,q)==7),name=False)
put(5,S(lambda r:(N(r,q)or 0)>=10),name=False)
put(6,S(lambda r:not has(r,q)))
put(7,S(lambda r:has(r,h)),name=False)
put(8,S(lambda r:N(r,h)==30),ev=[h])
put(9,S(lambda r:has(r,q) and has(r,h) and N(r,h)>=4*N(r,q)),ev=[h])
put(10,S(lambda r:has(r,g)),name=False)
put(11,S(lambda r:has(r,g) and N(r,g)!=14),ev=[g])
mx(lambda r:N(r,g)+N(r,y) if has(r,g) and has(r,y) else None,12,[g])
put(13,S(lambda r:N(r,y)==7),name=False)
put(14,S(lambda r:r[y].startswith('날수')),ev=[y])
put(15,S(lambda r:r[y]=='없음'))
put(16,S(lambda r:r[re_]=='적힘'),name=False)
put(17,S(lambda r:has(r,y) and r[re_]=='없음'),ev=[y])
put(18,S(lambda r:r[s]=='적힘'),name=False)
put(19,S(lambda r:r[s]=='없음'))
put(20,S(lambda r:has(r,w_)),ev=[w_])
mx(lambda r:N(r,w_),21,[w_])
put(22,S(lambda r:(N(r,q)or 0)>=10 and N(r,y)==7 and r[s]=='적힘'),name=False)
put(23,S(lambda r:N(r,q)==7 and has(r,w_)),ev=[w_])
put(24,S(lambda r:(N(r,q)or 0)>=10 and r[s]=='없음'),ev=[q])
m=statistics.median([N(r,q) for r in T if has(r,q)]); put(25,[],int(m) if m==int(m) else m,False)
Q=list(csv.DictReader(open('문항.csv',encoding='utf-8-sig')))
for a,b in zip(A,Q): assert str(a[0])==b['번호'] and bool(a[3])==(b['근거']=='예'),a
with open('답.csv','w',encoding='utf-8-sig',newline='') as f: csv.writer(f).writerows([['번호','값','이름','근거']]+A)
