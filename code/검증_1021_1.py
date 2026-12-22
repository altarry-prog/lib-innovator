# 검증원 1 (2026-12-22 10:21) 표준 규칙 D 와 C049-10, C049-11
import pandas as pd,re,sys
P='/home/claude/pub/'
S=pd.read_csv(P+'culture-standard/data/lbrry/latest.csv.gz',dtype=str,keep_default_na=False)
def sido(r):
    if r.CTPRVN_NM=='전남광주통합특별시':
        return '광주광역시' if r.SIGNGU_NM.replace('\u3000',' ').strip() in('동구','서구','남구','북구','광산구') else '전라남도'
    return r.CTPRVN_NM
def sgg(r):
    s=r.SIGNGU_NM.replace('\u3000',' ').strip()
    s=re.sub('^서울특별시 ','',s)
    s={'깅화군':'강화군','하양읍':'경산시','없음':''}.get(s,s)
    if r.CTPRVN_NM=='인천광역시':
        if s in('서해구','검단구','서구'): s='서구'
        if s in('제물포구','영종구','중구','동구'): s='중동'
    m=re.match(r'^(\S+시)\s+\S+구$',s)
    return m.group(1) if m else s
def ruleD(kinds):
    d=S[S.LBRRY_SE.isin(kinds)].copy(); d['sd']=d.apply(sido,axis=1); d['sg']=d.apply(sgg,axis=1)
    d['ord']=range(len(d)); n=[len(d)]
    def keep(d,key):
        k=d[key.notna()].assign(k=key[key.notna()]).sort_values(['REFERENCE_DATE','ord'],ascending=[False,True]).drop_duplicates('k')
        return pd.concat([k.drop(columns='k'),d[key.isna()]]).sort_values('ord')
    nm=d.LBRRY_NM.str.replace(r'\s','',regex=True)
    d=keep(d,d.sd+'|'+d.sg+'|'+nm); n.append(len(d))
    pre=re.compile('^(전라남도교육청|광주광역시교육청|전남광주통합특별시교육청)')
    nm=d.LBRRY_NM.str.replace(r'\s','',regex=True)
    d=keep(d,pd.Series([a+'|'+b+'|'+pre.sub('',x) if pre.match(x) else None for a,b,x in zip(d.sd,d.sg,nm)],index=d.index,dtype=object)); n.append(len(d))
    nm=d.LBRRY_NM.str.replace(r'\s','',regex=True)
    def k3(x,a):
        m=re.match('^(.*?교육청)(?!소속)(.*)$',x); y=x
        if m and m.group(2) not in('','도서관'): y=m.group(2)
        t=a.split('(')[0].split()[-2:]
        return y+'|'+' '.join(t) if len(t)==2 else None
    d=keep(d,pd.Series([k3(x,a) for x,a in zip(nm,d.RDNMADR)],index=d.index,dtype=object)); n.append(len(d))
    return d,n
if __name__=='__main__':
    D,n=ruleD(['공공도서관','어린이도서관']); A,n1=ruleD(['공공도서관']); print(n,n1)
    for d in(D,A):
        w='열람실|자료실|어린이실'; q=lambda c:d[c].str.replace(r'\s','',regex=True)
        a=q('LBRRY_NM').str.contains(w); b=q('CLOSE_DAY').str.contains(w)
        t=q('CLOSE_DAY').str.contains(r'\d{1,2}:\d{2}|\d{1,2}시')
        print(len(d),a.sum(),b.sum(),(a|b).sum(),(a|b).mean()*100,(a|(b&t)).sum(),(a|(b&t)).mean()*100)
        print(d[a|b].sd.value_counts().to_dict(), d[a].groupby(['sd','sg']).size().to_dict(), d.sd.nunique())
    print(list(S.columns), len(S)); print(D[D.CLOSE_DAY.str.contains('실')].CLOSE_DAY.to_list())
    for c in[c for c in S if 'HHMM' in c]: print(c,S[c][~S[c].str.match(r'^(\d\d:\d\d)?$')].unique()[:10])
