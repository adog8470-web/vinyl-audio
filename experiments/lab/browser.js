const {chromium}=require('playwright'),url=require('url')
;(async()=>{const browser=await chromium.launch({channel:'msedge',headless:true}),p=await browser.newPage({viewport:{width:1240,height:920}})
try{
p.on('pageerror',e=>console.error(e))
await p.goto(url.pathToFileURL(process.cwd()+'/V5/Simulator.html').href)
await p.getByText('Adaptive bass').waitFor({timeout:9000})
await p.screenshot({path:'V5/Preview.png'})
for(let [i,txt] of [[1,'Spectrum'],[6,'04:59'],[7,'Spectrum'],[8,'Track 1 / Bluetooth']]){
await p.waitForTimeout(300);await p.locator('#keys button').nth(i-1).click();await p.getByText(txt,{exact:true}).waitFor({timeout:6000});console.log(txt)}
if(require('fs').existsSync('V5/Wiring.html')){
await p.goto(url.pathToFileURL(process.cwd()+'/V5/Wiring.html').href)
await p.locator('#jump').selectOption('82');await p.screenshot({path:'V5/Map.png'});for(let i=1;i<=82;i++){await p.locator('#jump').selectOption(String(i));if(await p.locator('#map circle[stroke]').count()!==2)throw Error('wire '+i)};console.log('82 routes OK');console.log(await p.locator('#route').innerText())}
}finally{await browser.close()}})()

