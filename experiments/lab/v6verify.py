from pathlib import Path
p=Path('lab/v6test.cjs')
s=p.read_text().replace("console.log(await p.innerText('#state'),await p.innerText('#progress'))","""assert((await p.innerText('#state')).includes('Frequency'));assert.equal(await p.innerText('#progress'),'25:00')
await p.click('#mute')
for(let [n,expected] of [[1,'Paused'],[2,'Track 2'],[3,'Track 1']]){
 await p.evaluate(n=>{for(let i=0;i<n;i++)$('media').click()},n)
 await p.waitForTimeout(510);assert((await p.innerText('#state')).includes(expected));console.log(n,expected)
}
await p.click('#timer');await p.click('#timer')
for(let n=5;n<=60;n+=5){await p.locator('#dial').fill(''+n);assert.equal(await p.innerText('#mins'),n+' min')}
await p.click('#timer');await p.waitForTimeout(120);assert.equal(await p.innerText('#progress'),'60:00')
await p.evaluate(()=>{Date.now=()=>3600001;update()});assert.equal(await p.innerText('#progress'),'ALARM');await p.click('#timer');await p.waitForTimeout(120);assert.equal(await p.innerText('#progress'),'Timer idle');console.log('Timer and alarm OK')""")
p.write_text(s)
