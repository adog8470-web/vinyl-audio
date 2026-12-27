from pathlib import Path
p=Path('lab/build-steps.js')
s=p.read_text(encoding='utf8')
s=s.replace('function paint(){',"""let repair=false
try{repair=localStorage.getItem(key+'.repair')==='yes'&&[81,82].includes(pos)}catch{}
if(location.hash==='#fix'){
 repair=true;pos=81
 try{history.replaceState(null,'',location.pathname.endsWith('/Guided.html')?'#guide':'#guide')}catch{}
}
function paint(){""")
s=s.replace(" let vb=base,layer=''", """ const change=t&&({'64':['i59','i57','top','i61'],'63':['b56','b58','bottom','b54']})[t.id]
 if(change){
  const [from,to,side,ground]=change
  $('headline').textContent=t.name+'   •   '+from+' → '+to
  $('detail').innerHTML='<span style="background:#ffeadf">Old hole <b>'+from+'</b></span><span style="background:#d6f6eb">New hole <b>'+to+'</b></span><span>Keep the '+side+' red rail end in place</span>'
  $('hint').textContent='USB unplugged. Move only the marked end. Leave ground at '+ground+'. If the wire is already at '+to+', press Next.'
  if(repair){
   $('counter').textContent='Fix '+(pos-80)+' of 2 · Step '+(pos+1)
   $('forward').textContent=pos===81?'Next →':'Next: step 108 →'
  }
 }
 let vb=base,layer=''""")
s=s.replace(" if(t.stage===0&&!t.pts", """ if(change){
  const [from,to]=change,[ox,oy]=loc['A'+from],[nx,ny]=loc['A'+to]
  const sign=Math.sign(nx-ox),dy=pos===81?1:-1
  layer+='<g font-size="13" text-anchor="middle" font-weight="bold"><circle cx="'+ox+'" cy="'+oy+'" r="11" fill="#ae441a"/><text x="'+ox+'" y="'+(oy+5)+'" fill="white">×</text><circle cx="'+nx+'" cy="'+ny+'" r="12" fill="#00695e"/><text x="'+nx+'" y="'+(ny+5)+'" fill="white">✓</text><path d="M'+(ox+sign*14)+' '+oy+' h'+(sign*25)+' l'+(-sign*7)+' -5 m'+(sign*7)+' 5 l'+(-sign*7)+' 5" stroke="#00695e" stroke-width="3" fill="none"/>'
  for(const [x,txt,c] of [[ox,from,'#ae441a'],[nx,to,'#00695e']])layer+='<rect x="'+(x-20)+'" y="'+(oy+dy*29-10)+'" width="40" height="20" rx="5" fill="'+c+'"/><text x="'+x+'" y="'+(oy+dy*29+5)+'" fill="white">'+txt+'</text>'
  layer+='</g>'
 }
 if(t.stage===0&&!t.pts""")
s=s.replace("try{localStorage.setItem(key,String(pos))","try{localStorage.setItem(key+'.repair',repair?'yes':'no');localStorage.setItem(key,String(pos))")
s=s.replace("function advance(n){pos=", """function advance(n){
 if(repair&&pos===82&&n===1){repair=false;pos=107;paint();return}
 if(repair&&pos===81&&n===-1)repair=false
 pos=""").replace("onclick=()=>{pos=81;","onclick=()=>{repair=true;pos=81;").replace("onclick=()=>{pos=107;","onclick=()=>{repair=false;pos=107;").replace('onchange=()=>{pos=cuts','onchange=()=>{repair=false;pos=cuts').replace('{pos=0;paint()}','{repair=false;pos=0;paint()}')
p.write_text(s,encoding='utf8')
s=Path('lab/potcheck.cjs').read_text()
s=s.replace("await p.click('#fixpots');", """await p.goto(url.pathToFileURL(process.cwd()+'/R3-Build/Guided.html').href+'#fix');await p.reload();await p.screenshot({path:'R3-Build/Fix82.png'});""").replace("await p.click('#pots');","""await p.screenshot({path:'R3-Build/Fix83.png'});await p.click('#back');await p.click('#forward');await p.reload();await p.click('#forward');assert.match(await p.innerText('#counter'),/Step 108 /);""")
Path('lab/recheck.cjs').write_text(s)
