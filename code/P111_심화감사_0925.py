import csv,glob,sys,hashlib,math,datetime as D,collections as C
csv.field_size_limit(10**9)
d=sys.argv[1]
bid={}  # no -> list rows
for f in sorted(glob.glob(d+'/bid*.csv')):
    for r in csv.DictReader(open(f,encoding='utf-8-sig')):
        bid.setdefault(r['bidNtceNo'],{})[r['_id']]=r
res={}
for f in sorted(glob.glob(d+'/result*.csv')):
    for r in csv.DictReader(open(f,encoding='utf-8-sig')):
        res.setdefault(r['bidNtceNo'],{})[r['_id']]=r
print(len(bid),len(res))
norm=lambda s:''.join(c for c in s if c.isalnum())
# first-order row per no
first={}
for no,rows in bid.items():
    k=min(rows, key=lambda i:i.split('-')[1] if '-' in i[len(no):] else i)
    first[no]=rows[k]
grp=C.defaultdict(list)
for no,r in first.items(): grp[(r['dminsttCd'],norm(r['bidNtceNm']))].append((r['bidNtceDt'],no))
def dt(s): return D.datetime.strptime(s[:19],'%Y-%m-%d %H:%M:%S')
for mode in ('any','000'):
  samp=[]
  for no,rows in bid.items():
    z=[r for i,r in rows.items() if i[len(no):].startswith('-000')]
    if not z: continue
    r=z[0]
    if r['ntceKindNm']!='등록공고' or r['reNtceYn']!='N' or r['befBidBbancNo'].strip(): continue
    if any(w in r['bidNtceNm'] for w in('재공고','재입찰','재공모')): continue
    t=dt(r['bidNtceDt']); bad=False
    for t2,no2 in grp[(r['dminsttCd'],norm(r['bidNtceNm']))]:
        if no2!=no and t2<r['bidNtceDt'] and (t.date()-dt(t2).date()).days<=180: bad=True
    if bad: continue
    if r['bidMethdNm'].startswith('전자시담') or r['sucsfbidMthdNm'].startswith('수의시담'): continue
    rr=res.get(no,{})
    if mode=='000': rr={i:x for i,x in rr.items() if i[len(no):].startswith('-000')}
    st=[x for x in rr.values() if x['progrsDivCdNm'] in('유찰','개찰완료')]
    if not st: continue
    st.sort(key=lambda x:x['_id'])
    x=st[0]
    samp.append((no,r,x['progrsDivCdNm']=='유찰',max(y['opengDt'] for y in [x])))
  tr=[s for s in samp if s[1]['bidNtceDt']<='2022-12-31 99' and s[3]<='2022-12-31 99']
  te=[s for s in samp if s[1]['bidNtceDt']>='2023-01-01']
  print(mode,len(samp),len(tr),sum(s[2] for s in tr),len(te),sum(s[2] for s in te))
  if len(tr)==18340:
    base=sum(s[2] for s in tr)/len(tr)
    for name,key in (('기관',lambda r:r['dminsttCd']),('품목x낙찰',lambda r:(r['pubPrcrmntClsfcNm'],r['sucsfbidMthdNm']))):
        n=C.Counter();u=C.Counter()
        for s in tr: n[key(s[1])]+=1;u[key(s[1])]+=s[2]
        sc=lambda s:(u[key(s[1])]+10*base)/(n[key(s[1])]+10) if n[key(s[1])] else base
        k=math.ceil(len(te)/10)
        top=sorted(te,key=lambda s:(-sc(s),hashlib.sha256(('P111|'+s[0]).encode()).hexdigest()))[:k]
        print(name,k,sum(s[2] for s in top))
        lib=[s for s in te if '도서관' in s[1]['bidNtceNm'] or '독서' in s[1]['bidNtceNm']]
        k2=math.ceil(len(lib)/10)
        top=sorted(lib,key=lambda s:(-sc(s),hashlib.sha256(('P111|'+s[0]).encode()).hexdigest()))[:k2]
        print(' 도서관',len(lib),sum(s[2] for s in lib),k2,sum(s[2] for s in top))
    # 해마다 되풀이: 기관 지난 유찰률, 앞 해들로 익혀 다음 해
    allr=sorted(samp,key=lambda s:s[1]['bidNtceDt'])
    for Y in range(2019,2027):
        a=[s for s in samp if s[1]['bidNtceDt'][:4]<str(Y) and s[3][:4]<str(Y)]
        b=[s for s in samp if s[1]['bidNtceDt'][:4]==str(Y)]
        if not a or not b: continue
        bs=sum(s[2] for s in a)/len(a);n=C.Counter();u=C.Counter()
        for s in a: n[s[1]['dminsttCd']]+=1;u[s[1]['dminsttCd']]+=s[2]
        sc=lambda s:(u[s[1]['dminsttCd']]+10*bs)/(n[s[1]['dminsttCd']]+10) if n[s[1]['dminsttCd']] else bs
        k=math.ceil(len(b)/10);top=sorted(b,key=lambda s:(-sc(s),hashlib.sha256(('P111|'+s[0]).encode()).hexdigest()))[:k]
        print(Y,len(b),'유찰률 %.1f'%(100*sum(s[2] for s in b)/len(b)),'기관 위10%% %.1f'%(100*sum(s[2] for s in top)/k))
    break
