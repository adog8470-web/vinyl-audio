from pathlib import Path
p=Path('lab/twinpage.html')
s=p.read_text(encoding='utf8').replace('let step=0,wide=false,anim=false,clock','let step=0,wide=false,anim=false,clock,resume=0')
s=s[:s.index("$('demo').onclick=")]+"""$('demo').onclick=()=>{if(anim)return go(resume);resume=step;step=0;anim=true;show();$('demo').textContent='Stop preview';clock=setInterval(paint,100)}
show()
</script></html>"""
p.write_text(s,encoding='utf8')
p=Path('Twin8/vinyl_v5.py');s=p.read_text(encoding='utf8').replace('VinylAudio5','VinylAudioTwin8')
p.write_text(s,encoding='utf8')
