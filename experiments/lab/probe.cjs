const {chromium}=require('playwright'),fs=require('fs')
let svg='<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="840" viewBox="0 0 1080 840" font-family="Segoe UI,Arial,sans-serif">'
const ink='#132839',red='#cd293b',blue='#166cba',black='#17212a'
function rect(x,y,w,h,c,r=6){svg+='<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'" rx="'+r+'"/>'}
function text(x,y,s,n=21,c=ink,anchor='start'){svg+='<text font-size="'+n+'" font-weight="600" x="'+x+'" y="'+y+'" fill="'+c+'" text-anchor="'+anchor+'">'+s+'</text>'}
function path(d,c,w){svg+='<path d="'+d+'" stroke="'+c+'" fill="none" stroke-width="'+w+'" stroke-linecap="round"/>'}
function dot(x,y,r,c){svg+='<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="'+c+'"/>'}
rect(0,0,1080,840,'#e7eff3',0);rect(0,0,1080,103,ink,0)
text(30,43,'R3   /   Check the power rails',33,'white');text(30,81,'USB unplugged   •   No external power   •   Arduino leads disconnected',22,'#9cf0d2')
rect(24,124,1032,191,'white',14)
text(46,161,'1    Find the top right of your board',25)
text(48,202,'Row 1 at the top, like your photo.',20)
text(48,237,'Use the two stripes beside j.',20)
text(48,273,'The blue stripe is closer to j.',20,blue)
rect(559,139,473,162,'#edf1f2');rect(777,142,24,159,'#d5dde3')
for(let i=0;i<10;i++){
 const x=638+i*31+(i>=5?43:0);text(x,165,'abcdefghij'[i],16,ink,'middle')
 for(let y=181;y<300;y+=22)rect(x-4,y-4,8,8,'#637680',1)
}
for(let x of [582,607,980,1005]){
 const c=x===582||x===980?blue:red;text(x,166,c===blue?'−':'+',23,c,'middle')
 path('M'+(x+(c===blue?-10:10))+' 177v117',c,3)
 for(let y=202;y<=290;y+=22)rect(x-4,y-4,8,8,ink,1)
}
svg+='<rect x="958" y="143" width="69" height="154" rx="8" stroke="#008267" stroke-width="4" fill="none"/>'
text(621,187,'1',14);text(621,275,'5',14)
rect(24,331,1032,484,'white',14)
text(46,370,'2    Touch the probe tips to the free metal pins',25)
text(47,405,'Use two spare jumper wires in empty sockets. Keep their free ends apart.',20)
rect(63,429,362,350,'#e8edef')
for(let i=0;i<4;i++){
 let x=94+i*43;text(x,464,'ghij'[i],21,ink,'middle')
 for(let y=492;y<=761;y+=38)rect(x-7,y-7,14,14,'#526879',2)
}
text(268,498,'1',18);text(268,650,'5',18)
path('M301 488v276',blue,5);path('M405 488v276',red,5)
text(330,468,'−',34,blue,'middle');text(376,468,'+',34,red,'middle')
for(let x of [330,376])for(let y of [548,586,624,662,700])rect(x-7,y-7,14,14,ink,2)
for(let [x,y,Y,c,n,title] of [[330,586,508,black,blue,'BLACK  /  COM'],[376,662,699,red,red,'RED  /  VΩ']]){
 dot(x,y,18,n);dot(x,y,12,'white');path('M'+x+' '+y+' C466 '+y+' 458 '+Y+' 565 '+Y,c,8)
 rect(556,Y-12,55,24,ink,3);path('M611 '+Y+' H674','#8797a4',7)
 path('M654 '+Y+' L746 '+(Y-25),'#647581',7);path('M744 '+(Y-25)+' l107 -29',c,24)
 path('M746 '+(Y-40)+' l8 30',c,9);dot(654,Y,14,'#ffca45');dot(654,Y,5,ink)
 text(676,Y+44,title,23,c);text(498,Y+43,'Metal pin',17)
}
text(469,601,'Yellow dots = contact points',19,'#805106')
text(467,789,'Do not push meter probes into the sockets.',18)
svg+='</svg>'
fs.writeFileSync('R3-Build/Probe.svg',svg)
;(async()=>{let b=await chromium.launch({channel:'msedge'});try{let p=await b.newPage({viewport:{width:1080,height:840}});await p.setContent('<body style="margin:0">'+svg+'</body>');await p.screenshot({path:'R3-Build/Probe.png'})}finally{await b.close()}})()
