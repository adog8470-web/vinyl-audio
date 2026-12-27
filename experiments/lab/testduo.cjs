const {chromium}=require('playwright'),assert=require('assert')
;(async()=>{let b=await chromium.launch({channel:'msedge'});try{let p=await b.newPage({viewport:{width:1520,height:1960}})
p.on('pageerror',console.log)
await p.goto(require('url').pathToFileURL(process.cwd()+'/Twin8-Duo/Guide.html').href)
await p.screenshot({path:'Twin8-Duo/Preview.png'})
await p.setViewportSize({width:880,height:1120});await p.locator('svg').screenshot({path:'lab/duoview.png'})
console.log(await p.evaluate(()=>{for(let i=1;i<=76;i++){
 $('next').click();const vb=$('board').viewBox.baseVal
 for(let h of parts[i-1].ends){const [a,b]=xy(h);if(a<vb.x||a>vb.x+vb.width||b<vb.y||b>vb.y+vb.height)throw Error(h)}
}return step}))
await p.selectOption('#pick','23');await p.click('#demo');await p.waitForTimeout(500);await p.click('#demo');await p.reload();assert.equal(await p.inputValue('#pick'),'23')
}finally{await b.close()}})()
