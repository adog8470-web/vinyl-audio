from pathlib import Path
p=Path('lab/place-test.cjs').read_text().replace('1170','1250').replace('585','625')
p=p.replace("await p.addStyleTag", """console.log(await p.evaluate(()=>{
const count=()=>Array.from(document.querySelectorAll('#wires g')).filter(x=>x.style.display!=='none').length
if(count()!==86)throw Error('default')
for(const [id,a,b] of w){let path=document.querySelector('#wires [data-wire="'+id+'"] path');for(let [l,h] of [[0,a],[path.getTotalLength(),b]]){let pt=path.getPointAtLength(l);if(Math.hypot(pt.x-loc[h][0],pt.y-loc[h][1])>.2)throw Error(id)}}
let results=[];for(let opt of view.options){view.value=opt.value;view.onchange();results.push(count())}
document.getElementById('reset').click();if(count()!==86)throw Error('reset')
return results}))
await p.addStyleTag""")
Path('lab/route-test.cjs').write_text(p)
