const fs=require('fs'),read=f=>fs.readFileSync('lab/'+f,'utf8')
const dir='R3-OneChip/'
if(!fs.existsSync('lab/wired-base.html'))fs.copyFileSync(dir+'Wired.html','lab/wired-base.html')
let s=read('wired-base.html').replace('<nav>',()=>read('guide-ui.html')+'<nav><button id="begin">Guided assembly →</button>').replace('</script>',()=>read('guided.js')+'</script>')
for(let file of ['Wired','Placement','Guided'])fs.writeFileSync(dir+file+'.html',s)
