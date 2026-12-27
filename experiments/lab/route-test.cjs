const {chromium}=require('playwright'),url=require('url')
;(async()=>{const browser=await chromium.launch({channel:'msedge',headless:true}),p=await browser.newPage({viewport:{width:2000,height:1250}});try{
p.on('pageerror',e=>console.error(e))
await p.goto(url.pathToFileURL(process.cwd()+'/R3-OneChip/Placement.html').href)
console.log(await p.evaluate(()=>{
const count=()=>Array.from(document.querySelectorAll('#wires g')).filter(x=>x.style.display!=='none').length
if(count()!==86)throw Error('default')
for(const [id,a,b] of w){let path=document.querySelector('#wires [data-wire="'+id+'"] path');for(let [l,h] of [[0,a],[path.getTotalLength(),b]]){let pt=path.getPointAtLength(l);if(Math.hypot(pt.x-loc[h][0],pt.y-loc[h][1])>.2)throw Error(id)}}
let results=[];for(let opt of view.options){view.value=opt.value;view.onchange();results.push(count())}
document.getElementById('reset').click();if(count()!==86)throw Error('reset')
return results}))
await p.addStyleTag({content:'nav{display:none!important}'});await p.locator('svg').screenshot({path:'R3-OneChip/Placement.png'})
await p.setViewportSize({width:1000,height:625})
await p.locator('svg').screenshot({path:'lab/small.png'})
console.log(await p.evaluate(()=>{let k=0;for(let id of ['part','wire']){let el=document.getElementById(id);for(let opt of [...el.options].slice(1)){el.value=opt.value;el.onchange();const count=document.querySelectorAll('#layer circle').length;if(count!==(id==='part'?pins.filter(x=>x[0]===opt.value).length:2))throw Error(opt.value);k++}}return k}))
}finally{await browser.close()}})()

