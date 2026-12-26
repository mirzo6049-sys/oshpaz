// node render_ep.js 2 [t1,t2,...]  stills st2-NN.jpg, or the whole silent film v2.mp4. Needs the pictures named in epN.json, logo.png, node_modules
const {chromium}=require('playwright'),fs=require('fs'),{spawn}=require('child_process');
(async()=>{const N=process.argv[2],E=JSON.parse(fs.readFileSync(`ep${N}.json`,'utf8'));fs.writeFileSync(`p${N}.html`,fs.readFileSync('ep.html','utf8').replace('EP_JSON',()=>JSON.stringify(E)));
const b=await chromium.launch(),q=await b.newPage({viewport:{width:1080,height:1920}});q.on('pageerror',e=>console.log('ERR',e.message));await q.goto(`file://${process.cwd()}/p${N}.html`);await q.evaluate(()=>Promise.all([document.fonts.ready,...[...document.images].map(i=>i.decode())]));
if(process.argv[3]){let i=0;for(const t of process.argv[3].split(',')){await q.evaluate(t=>R(t),+t);await q.screenshot({path:`st${N}-${String(i++).padStart(2,'0')}.jpg`,type:'jpeg',quality:85})}return b.close()}
const f=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',`v${N}.tmp.mp4`],{stdio:['pipe','inherit','inherit']});
for(let i=0;i<E.dur*30;i++){await q.evaluate(t=>R(t),i/30);const s=await q.screenshot({type:'jpeg',quality:92});if(!f.stdin.write(s))await new Promise(r=>f.stdin.once('drain',r));if(i%90==0)console.log(i)}
f.stdin.end();const k=await new Promise(r=>f.on('close',r));await b.close();if(k)throw k;fs.renameSync(`v${N}.tmp.mp4`,`v${N}.mp4`);console.log('DONE')})()
