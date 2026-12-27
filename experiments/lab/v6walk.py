from pathlib import Path
d=Path('V6-Beat')
s=(d/'Layout.html').read_text(encoding='utf8')
base=s.split('<script>')[1].split('const colors=')[0]
(d/'Guided.html').write_text(Path('lab/v6walk.html').read_text(encoding='utf8').replace('BASE_CODE',base),encoding='utf8')
if 'Guided.html' not in s:
 s=s.replace('<nav><fieldset>','<nav><a href="Guided.html" style="background:#8eefd0;color:#102a3a;border-radius:8px;padding:10px 15px;font-weight:700;text-decoration:none">Guided assembly →</a><fieldset>')
 (d/'Layout.html').write_text(s,encoding='utf8')
