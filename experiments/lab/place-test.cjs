const {chromium}=require('playwright'),url=require('url')
;(async()=>{const browser=await chromium.launch({channel:'msedge',headless:true}),p=await browser.newPage({viewport:{width:2000,height:1170}});try{
p.on('pageerror',e=>console.error(e))
await p.goto(url.pathToFileURL(process.cwd()+'/R3-OneChip/Placement.html').href)
await p.addStyleTag({content:'nav{display:none!important}'});await p.locator('svg').screenshot({path:'R3-OneChip/Placement.png'})
await p.setViewportSize({width:1000,height:585})
await p.locator('svg').screenshot({path:'lab/small.png'})
console.log(await p.evaluate(()=>{let k=0;for(let id of ['part','wire']){let el=document.getElementById(id);for(let opt of [...el.options].slice(1)){el.value=opt.value;el.onchange();const count=document.querySelectorAll('#layer circle').length;if(count!==(id==='part'?pins.filter(x=>x[0]===opt.value).length:2))throw Error(opt.value);k++}}return k}))
}finally{await browser.close()}})()

