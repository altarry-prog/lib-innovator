"""P130 정답(한 사람 표시, S1): 글마다 손으로 적은 풀이 부호를 날짜로 편다. 뜻은 출품/시연/쉬는-날-달력/시험.md.
부호: w월=매주 / n2,4월=그 달의 둘째·넷째 월요일 / j2,4월=둘째·넷째 '주' 월요일(풀이 둘) / jL월=마지막 주
 H=공휴일(겹친 일요일도 닫음) / Hx=공휴일(일요일 제외, 겹칠 때 안 적음) / S=1월 1일 / L=설·추석 연휴(대체는 안 적음)
 Ls=연휴(대체 포함) / D=설날·추석(폭 안 적음) / T=설·추석 당일 / N=노동절 / E30,E31=12월 30·31일
 A | B = 방마다 다른 두 표(O=늘 엶). 번호는 빈 글을 뺀 글 101가지를 글자 차례로 세운 순서."""
import datetime as D, calendar
요일 = '월화수목금토일'
표 = """1 j1,3월 H;2 S L;3 j2,4월 H;4 w월 H;5 H;6 w금 H;7 w금 H;8 w금 H E31;9 w금 H;10 w금 H
11 n2,4월 H S L;12 n2,4월 Hx S L;13 n2,4월 H;14 j2,4금 S L;15 j2,4금 S L;16 j2,4월 S L;17 j2,4월;18 j2,4월 S L;19 j2,4월 L;20 j2,4화 H
21 j2,4금 H | w금 H;22 n2,4금 S Ls;23 n2,4월 S Ls;24 j2,4월;25 n2,4월 H;26 n1,3월 H;27 n2,4월 H;28 j2,4월 H;29 jL월 H;30 n1금 H
31 n1목 H;32 n1월 H;33 n1,3월 H;34 w금;35 w금 H;36 w금 H;37 w금 H;38 w월;39 w월 H;40 w월 H
41 w월 H;42 w월 H E30 E31;43 w월 H;44 w월 H;45 w월 Hx;46 w월 H;47 w월 H;48 w월 H;49 w월 H;50 j1,3월 H
51 w토 w일 H;52 w화 H;53 w화 H;54 w금 H;55 w금 H;56 w금 H;57 w월;58 w월 H;59 w월 H;60 w월 H
61 w월 H;62 w월 H;63 w월 H;64 w월 H E31;65 w일;66 w일 H;67 w화 Hx;68 n3월 S T;69 S D;70 S T
71 O;72 O | S L n2월;73 w월 H;74 w월 Hx S L;75 w월 H;76 w월 H;77 w월 H E31;78 w월 H;79 w월 H N;80 w월 Hx E31
81 w월 Hx;82 w월 H;83 w일 H;84 w일 H;85 w일 w월 H;86 w일 H;87 Hx;88 w월 H | S L;89 n1,3월 Hx S L;90 n1,3월 H
91 n1월 S T;92 j1,3금 L;93 j1,3금 S L;94 j1,3월;95 j1,3월 S L;96 j1,3월 S L;97 j1,3월 L;98 j1,3월 S L;99 n1,3금 S Ls;100 n1,3월 S Ls
101 j1,3월"""
부호 = {int(p.split(' ',1)[0]): p.split(' ',1)[1] for p in 표.replace('\n',';').split(';')}
대체 = {(2,9),(5,3),(7,19),(8,16),(10,4),(10,11),(12,27)}
연휴 = {(2,6),(2,7),(2,8),(9,14),(9,15),(9,16)}
당일 = {(2,7),(9,15)}
공휴 = 연휴 | 대체 | {(1,1),(3,1),(5,1),(5,5),(5,13),(6,6),(7,17),(8,15),(10,3),(10,9),(12,25)}

def 한부호(c, d):
    """(답, 까닭). 답 = 닫 / 엶 / 못"""
    md, w = (d.month, d.day), 요일[d.weekday()]
    예 = lambda b: ('닫' if b else '엶', '')
    if c == 'O': return 예(False)
    if c[0] == 'w': return 예(c[1] == w)
    if c[0] in 'nj':
        if c[-1] != w: return 예(False)
        말 = calendar.monthrange(d.year, d.month)[1]
        첫 = (D.date(d.year, d.month, 1).weekday()+1) % 7      # 1일이 든 줄에서 앞의 빈 칸 수(일요일 시작)
        줄 = (d.day-1+첫)//7+1; 끝줄 = (말-1+첫)//7+1; 째 = (d.day-1)//7+1
        if c[1] == 'L': a, b = d.day+7 > 말, 줄 == 끝줄
        else:
            수 = {int(x) for x in c[1:-1].split(',')}; a, b = 째 in 수, 줄 in 수
        if c[0] == 'n' or a == b: return 예(a)
        return '못', 'ㄱ'
    if c == 'H': return 예(md in 공휴)
    if c == 'Hx': return ('못','ㄴ') if md in 공휴 and w == '일' else 예(md in 공휴)
    if c == 'S': return 예(md == (1,1))
    if c == 'T': return 예(md in 당일)
    if c == 'Ls': return 예(md in 연휴 or md == (2,9))
    if c == 'L': return ('못','ㄷ') if md == (2,9) else 예(md in 연휴)
    if c == 'D': return 예(True) if md in 당일 else ('못','ㄷ') if md in 연휴 or md == (2,9) else 예(False)
    if c == 'N': return 예(md == (5,1))
    if c in ('E30','E31'): return 예(md == (12,int(c[1:])))
    raise ValueError(c)

def 정답(n, d):
    쪽 = []
    for p in 부호[n].split('|'):
        v = [한부호(c, d) for c in p.split()]
        쪽.append(('닫','') if ('닫','') in v else next((x for x in v if x[0] == '못'), ('엶','')))
    if len(쪽) == 2 and 쪽[0][0] != 쪽[1][0]: return '못', 'ㄹ'
    return 쪽[0]
