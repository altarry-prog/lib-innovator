"""검증원-5(12-23 04:21): P099 시험.md 2~6절만 보고 2023년 말 판을 되살리고 바닥선 ①을 다시 센다.
3절 갈래 규칙은 시험 글에 없어 '다듬은 제목이 곧 갈래'로만 돌린다(주장과 같은 값이 나올 수 없는 셈). 쓰는 법: python3 이파일 <data/ordinance 폴더>"""
import csv,re,sys,os,unicodedata
from collections import Counter
B=sys.argv[1]
표=re.compile(r'[<\[〈【（(＜［]?\s*(본\s*조\s*신설|조문\s*신설|조\s*신설)\s*[,:]?\s*[\'‘’]?(\d{4}|\d{2})')
제목표=re.compile(r'^\s*[<\[〈【（(＜［]\s*신설\s*[\'‘’]?(\d{4}|\d{2})')
장표=re.compile(r'본\s*장\s*신설\s*(\d{4}|\d{2})')
Y=lambda s:int(s) if len(s)==4 else (2000+int(s) if int(s)<50 else 1900+int(s))
def 해들(s): return [int(x) for x in re.findall(r'(?<!\d)((?:19|20)\d\d)(?!\d)',s)]
def 다듬(t):
    t=re.sub(r'[(（\[<].*?[)）\]>]','',t);t=re.sub(r'[\s·ㆍ・‧,，]','',t);return re.sub(r'등$','',t)
def 종류(n):
    for k,ws in(('서점',['서점']),('작은도서관',['작은도서관']),('도서관',['도서관']),('독서',['독서','책읽'])):
        if any(w in n.replace(' ','') for w in ws): return k
    return '그밖'
rows=[r for r in csv.DictReader(open(B+'/index.csv',encoding='utf-8-sig')) if r['종류']=='조례']
뺌=Counter();쓸=[]
for r in rows:
    f=f"{B}/text/{r['경로']}.md"
    if not os.path.exists(f): 뺌['글 없음']+=1;continue
    t=unicodedata.normalize('NFC',open(f,encoding='utf-8').read());t=re.sub(r'^---\n.*?\n---\n','',t,count=1,flags=re.S)
    본,_,부=t.partition('\n## 부칙');y=int(r['공포일자'][:4])
    머리=re.findall(r'부\s*칙((?:\s*[<(〈\[][^>)〉\]\n]*[>)〉\]])*)',부)
    첫=next(iter(해들(머리[0]) if 머리 else []),None) if 머리 else None
    if r['제개정구분']=='제정' and y>=2024: 뺌['1 제정']+=1;continue
    if '전부개정' in r['제개정구분'] and y>=2024: 뺌['2 전부개정']+=1;continue
    if 첫 and 첫>=2024: 뺌['3 첫 부칙']+=1;continue
    if any('전부' in h and any(2024<=z<=2026 for z in 해들(h)) for h in 머리): 뺌['4 부칙 전부개정']+=1;continue
    if y>=2024 and not 첫 and not any(z<=2023 for z in 해들(t)): 뺌['5 제정 해 모름']+=1;continue
    조=[]
    for m in re.finditer(r'^##### (제\d+조(?:의\d+)?)\s*(?:[(（]([^\n]*?)[)）])?[ \t]*([^\n]*)\n(.*?)(?=^#{1,5} |\Z)',본,re.S|re.M):
        제=(m[2] or '').strip();글=m[3]+'\n'+m[4]
        if not 제 or 제.startswith('삭제'): continue
        ys=[Y(a[1]) for a in 표.findall(글)]
        if not ys:
            q=제목표.match(글.lstrip());ys=[Y(q[1])] if q else [Y(a) for a in 장표.findall(글)]
        조.append((다듬(제),max(ys) if ys else 0))
    쓸.append((r['자치법규ID'],종류(r['자치법규명']),조))
print('조례',len(rows),'뺌',dict(뺌),'쓸',len(쓸),Counter(k for _,k,_ in 쓸))
print('신설 조',Counter(y for *_,j in 쓸 for _,y in j if y>=2024))
판={i:{a for a,y in j if y<2024} for i,_,j in 쓸}
시험=[]
for i,k,j in 쓸:
    정={a for a,y in j if y in(2025,2026)}-판[i]
    if 정 and not any(y==2024 for _,y in j): 시험.append((i,k,정))
print('시험 조례(제목=갈래)',len(시험),'2024 신설 있는 조례',sum(any(y==2024 for _,y in j) for *_,j in 쓸))
def 잰(같은):
    n=0
    for i,k,정 in 시험:
        c=Counter(a for x,kk,_ in 쓸 if not 같은 or kk==k for a in 판[x])
        n+=bool(set([a for a,_ in sorted(c.items(),key=lambda z:(-z[1],z[0])) if a not in 판[i]][:5])&정)
    return n
print('제목이 갈래일 때 ①가',잰(0),'①나',잰(1),'/',len(시험))
