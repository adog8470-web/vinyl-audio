const {chromium}=require('playwright'),url=require('url'),assert=require('assert')
;(async()=>{let b=await chromium.launch({channel:'msedge'});try{let p=await b.newPage({viewport:{width:1040,height:760}})
p.on('pageerror',e=>console.log(e))
await p.goto(url.pathToFileURL(process.cwd()+'/R3-OneChip/Guided.html').href)
await p.click('#forward',{timeout:3000});await p.reload();assert.match(await p.innerText('#counter'),/Step 2 /)
await p.screenshot({path:'lab/walk.png'})
await p.click('#back')
console.log(await p.evaluate(()=>{
let found=new Set()
for(let i=0;i<137;i++){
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
