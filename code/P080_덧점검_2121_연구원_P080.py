#!/usr/bin/env python3
"""P080 둘째 바퀴 덧점검(정의_2121 의 값을 본 뒤에 더함, 주장 판정에는 안 씀): 문턱 위 이어지는 칸의 모양, 가장 작은 값, 총람 264㎡ 둘레. 관 이름은 찍지 않는다."""
import contextlib, importlib.util, io, os, sys
여기 = os.path.dirname(os.path.abspath(__file__))
뿌리 = sys.argv[1] if len(sys.argv) > 1 else os.path.join(여기, '..', '..')
sys.argv = ['x', 뿌리]
sp = importlib.util.spec_from_file_location('본', os.path.join(여기, 'P080_다른자료_2121_연구원_P080.py'))
본 = importlib.util.module_from_spec(sp)
with contextlib.redirect_stdout(io.StringIO()):
    sp.loader.exec_module(본)
    a = 본.모으기(본.면목, '면적'); b = 본.모으기(본.책목, '장서')
칸 = lambda x, s, w, n: [int(((x >= s + i * w) & (x < s + (i + 1) * w)).sum()) for i in range(n)]
f = a[~a.곳.isin(본.표곳)].v
print('면적 겹치지 않는 곳 33부터 5㎡씩', 칸(f, 33, 5, 10), '최소', f.min(), '| 모두', 칸(a.v, 33, 5, 10), a.v.min())
print('장서 겹치지 않는 곳 1000부터 250씩', 칸(b[~b.곳.isin(본.표곳)].v, 1000, 250, 8), '| 모두', 칸(b.v, 1000, 250, 8), b.v.min())
print('전국 장서 1000부터 100씩', 칸(본.m.v, 1000, 100, 20), '최소', 본.m.v.min())
s = 본.작.copy(); y = 본.pd.to_numeric(s.BOOK_CO, errors='coerce')
print('표준 장서(겹침 안 지움) 1000부터 250씩', 칸(y, 1000, 250, 8))
v = 본.u.v
print('총람 264 둘레 k1.15', 본.비례(v, 264, 1.15), 'k1.30', 본.비례(v, 264, 1.3), '50㎡', 본.고정(v, 264, 50), '264 아래', int((v < 264).sum()), '264~330', int(((v >= 264) & (v < 330)).sum()), '딱264~265', int(((v >= 264) & (v < 265)).sum()), '최소', v.min())
