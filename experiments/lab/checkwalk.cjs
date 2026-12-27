const {chromium}=require('playwright'),fs=require('fs'),assert=require('assert')
;(async()=>{let b=await chromium.launch({channel:'msedge'});try{
let p=await b.newPage({viewport:{width:1100,height:760}})
p.on('pageerror',console.log)
p.setDefaultTimeout(3500)
await p.goto(require('url').pathToFileURL(process.cwd()+'/V6-Beat/Layout.html').href)
await p.click('a[href="Guided.html"]')
await p.waitForSelector('#next')
let steps=await p.evaluate(()=>{
 const visited=new Set()
 for(let i=0;i<68;i++){
 const p=order[i],svg=$('drawing'),v=svg.viewBox.baseVal
 if(visited.has(p.i)||index!==i||$('marks').querySelectorAll('circle').length!==2*p.detail.length)throw Error('step '+i)
 visited.add(p.i)
 for(const [h] of p.labels){
 let [x,y]=xy(h);if(p.b==='B')y+=553
 if(x<v.x||y<v.y||x>v.x+v.width||y>v.y+v.height)throw Error('clipping '+i)
 }
 $('next').click()
 }
 if(!$('next').disabled||visited.size!==68)throw Error('finish')
 return order.map((t,i)=>[i+1,t.b,stages[t.stage][1],t.name,t.detail.map(d=>d.join(' = ')).join(' | '),t.hint,t.alert])
})
fs.writeFileSync('V6-Beat/Steps.csv','\ufeffStep,Board,Stage,Item,Terminals,Review,Check\n'+steps.map(r=>r.map(t=>JSON.stringify(''+t)).join(',')).join('\n'))
await p.click('#prev');await p.reload();assert.equal(await p.inputValue('#pick'),'67')
await p.selectOption('#pick','37');await p.click('#next');assert.match(await p.innerText('#board'),/Uno R3/)
await p.click('#zoom');await p.click('#all');await p.click('#zoom');await p.click('#all')
await p.selectOption('#pick','17');await p.screenshot({path:'V6-Beat/Display-step.png'})
await p.selectOption('#pick','54');await p.screenshot({path:'V6-Beat/Dial-step.png'})
console.log(steps.length,steps[54],steps[67])
}finally{await b.close()}})()
