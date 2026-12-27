const fs=require('fs')
function steps(path){
const html=fs.readFileSync(path,'utf8'),raw=html.match(/const pins=(.*?),w=(.*?),loc=(.*?),\$=/)
const pins=JSON.parse(raw[1]),w=JSON.parse(raw[2]),loc=JSON.parse(raw[3])
const pinEls=[...new Set(pins.map(x=>x[0]))].map(ref=>({dataset:{ref}}))
const src=html.slice(html.indexOf('const keys=['),html.indexOf('const ids=new Map')).replace(/.*phase.*add.*/,'')
return Function('pins','w','loc','pinEls','todo','stages',src+';return seq.map(t=>[t.name,...t.pts])')(pins,w,loc,pinEls,[],Array(8))
}
const old=steps('lab/pre-knob.html'),now=steps('R3-Build/Guided.html')
fs.writeFileSync('lab/oldSteps.json',JSON.stringify(old))
old.forEach((t,i)=>{if(t.join()!=now[i].join()||['J59','J60','J63','J64','J32','J37','P1','P2'].includes(t[0]))console.log(i+1,t,now[i])})
