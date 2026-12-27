const fs=require('fs'),read=f=>fs.readFileSync('lab/'+f,'utf8')
const dir='R3-Build/'
fs.copyFileSync(dir+'Placement.html','lab/assembly-base.html')
let s=read('assembly-base.html').replace('<nav>',()=>read('build-ui.html')+'<nav><button id="begin">Guided assembly →</button>').replace('</script>',()=>read('build-steps.js')+'</script>')
for(let file of ['Wired','Placement','Guided'])fs.writeFileSync(dir+file+'.html',s)

