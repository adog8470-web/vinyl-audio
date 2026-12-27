from pathlib import Path
import csv,base64
s=Path('V5/layout.py').read_text(encoding='utf8')
exec(s[:s.index('for j,x in enumerate')].replace("in 'AB'","in 'A'").replace("    wire('A'+('+' if r=='P' else '-')+'1','B'+r+'1',n)",''))
data=list(csv.reader(open('V5/Review/Parts.csv')))[1:]
def place(name,hs):
 rows=[r for r in data if r[0]==name]
 part(name,hs,' '.join(r[1] for r in rows),[r[3] for r in rows])
for i,x in enumerate([41,49]):
 place('U'+str(i+1),holes('A','e',*range(x,x+8))+holes('A','f',*range(x+7,x-1,-1)))
 place(f'C{i+1} 100n',[f'Ah{x}',f'AG{34+i*6}'])
for i in range(10):
 x=1+4*i
 place(f'S{i+1}',[f'A{r}{k}' for k in (x,x+2) for r in 'ef'])
 if i<4:place(f'RP{i+1} 10k',[f'Aj{x+2}',f'AP{3+3*i}'])
 for j in range(2):
  n=i+1+j*10
  place(f'LED{n}',holes('A','i' if not j else 'b',x+1,x+3))
  place(f'R{n} 2k',['A'+('j' if not j else 'a')+str(x+3),'A'+('G' if not j else '-')+str([3,6,10,13,16,20,23,27,29,33][i])])
place('P1',holes('A','j',61,62,63))
place('P2',holes('A','a',61,62,63))
place('Q1',holes('A','d',57,58,59))
place('RB 1k',holes('A','b',60,58))
place('RD 10k',['Aa58','A-47'])
place('BZ1',holes('A','h',57,59))
place('D1',holes('A','j',57,59))
assert len(pins)==len(data)
exec(s[s.index('owners={}'):s.index('with (out/')]+s[s.index('# Reconstruct'):s.index('def rect')])
print(len(pins),len(wires),len(used))
assert all(h[0]=='A' for h in used)

