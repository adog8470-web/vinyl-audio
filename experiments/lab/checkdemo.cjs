const {chromium}=require('playwright'),assert=require('assert')
;(async()=>{const b=await chromium.launch({channel:'msedge'});try{let p=await b.newPage({viewport:{width:1050,height:960}});let errors=[];p.on('pageerror',e=>errors.push(e.message));p.setDefaultTimeout(3000)
await p.goto(require('url').pathToFileURL(process.cwd()+'/V6-Beat/CenterBeat/Demo.html').href)
await p.waitForTimeout(1100)
await p.screenshot({path:'V6-Beat/CenterBeat/Browser-preview.png'})
for(let index=0;index<15;index++){await p.selectOption('#mode',{index});await p.waitForTimeout(50)}
await p.click('#timer');await p.fill('#dial','35');await p.click('#timer');await p.waitForTimeout(70);assert.equal(await p.innerText('#time'),'35:00')
await p.selectOption('#mode',{index:0});for(let i=0;i<5;i++)await p.click('#change');assert.equal(await p.innerText('#notice'),'Countdown • 5 minutes per LED');await p.click('#change');await p.dblclick('#timer');await p.waitForTimeout(100);assert.equal(await p.innerText('#state'),'idle');await p.click('#fast');await p.waitForTimeout(3200);assert.equal(await p.innerText('#state'),'alarm');await p.click('#clear');await p.click('#media',{clickCount:2});await p.waitForTimeout(450);assert((await p.innerText('#track')).includes('Track 2'));assert.deepEqual(errors,[]);console.log('15 modes, timer, alarm and double tap OK')
}finally{await b.close()}})()


