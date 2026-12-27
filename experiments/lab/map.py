import csv,json
from pathlib import Path
def rows(f):return list(csv.reader(open('V5/Review/'+f+'.csv')))[1:]
Path('V5/Wiring.html').write_text(Path('lab/map.html').read_text(encoding='utf8').replace('=DATA,','='+json.dumps([rows('Jumpers'),rows('Parts')])+','),encoding='utf8')
