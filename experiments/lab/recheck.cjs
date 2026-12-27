const {chromium}=require('playwright'),url=require('url'),assert=require('assert')
;(async()=>{let b=await chromium.launch({channel:'msedge'});try{let p=await b.newPage({viewport:{width:1040,height:760}})
p.on('pageerror',e=>console.log(e))
await p.goto(url.pathToFileURL(process.cwd()+'/R3-Build/Guided.html').href)
await p.click('#forward',{timeout:3000});await p.reload();assert.match(await p.innerText('#counter'),/Step 2 /)
await p.screenshot({path:'R3-Build/FirstStep.png'})
await p.goto(url.pathToFileURL(process.cwd()+'/R3-Build/Guided.html').href+'#fix');await p.reload();await p.screenshot({path:'R3-Build/Fix82.png'}); assert.match(await p.innerText('#detail'),/i57/);await p.click('#forward');assert.match(await p.innerText('#detail'),/b58/);await p.screenshot({path:'R3-Build/Fix83.png'});await p.click('#back');await p.click('#forward');await p.reload();await p.click('#forward');assert.match(await p.innerText('#counter'),/Step 108 /);assert.match(await p.innerText('#detail'),/a54.*a56.*a58/s);await p.screenshot({path:'R3-Build/Volume.png'});await p.click('#forward');assert.match(await p.innerText('#detail'),/j61.*j59.*j57/s);await p.screenshot({path:'R3-Build/Timer.png'});await p.selectOption('#phase','0');await p.screenshot({path:'R3-Build/FirstStep.png'});console.log(await p.innerText('#detail'))
console.log(await p.evaluate(()=>{
for (const r of 'abcdefghij') for(let i=1;i<=63;i++) if(!loc['A'+r+i])throw Error('missing '+r+i)
for(const h of [...pins.map(t=>t[2]),...w.flatMap(t=>t.slice(1,3))])if(!loc[h])throw Error('missing '+h)
let found=new Set()
for(let i=0;i<127;i++){
 let el=[...document.querySelectorAll('[data-ref],#wires [data-wire]')].filter(e=>e.style.display!=='none'&&e.style.opacity==='1')
 if(el.length!==1||found.has(el[0]))throw Error('bad item '+i)
 found.add(el[0])
 let vb=document.querySelector('svg').viewBox.baseVal
 for(let c of document.querySelectorAll('#layer circle')){
 let x=+c.getAttribute('cx'),y=+c.getAttribute('cy')
 if(x<vb.x||y<vb.y||x>vb.x+vb.width||y>vb.y+vb.height)throw Error('offscreen '+i)
 }
 document.getElementById('forward').click()
}
return found.size}))
assert(await p.isDisabled('#forward'));await p.click('#leave');assert(await p.isVisible('#begin'));await p.click('#begin');await p.selectOption('#phase','2');await p.click('#focus');await p.keyboard.press('ArrowRight')
console.log(await p.innerText('#counter'))
}finally{await b.close()}})()
