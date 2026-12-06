// Gera a imagem 1080x1350 de uma notícia no padrão ISL BLADE (sem fotos de terceiros).
// Uso: NODE_PATH=$(npm root -g) node render_noticia.js '{"tag":"Notícia","l1":"Linha 1","l2":"Linha 2","k":"Cidade · País","w":"PALAVRA"}' saida.jpg
const {chromium}=require('playwright');const fs=require('fs');const path=require('path');
(async()=>{const j=JSON.parse(process.argv[2]);const out=path.resolve(process.argv[3]||'noticia.jpg');
let h=fs.readFileSync(path.join(__dirname,'post.html'),'utf8').replace('background-image:url(__IMG__);','');
const esc=x=>String(x||'').replace(/[&<>"]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const R={POSTER:`<div class="poster"><div class="k">${esc(j.k)}</div><div class="w">${esc(j.w)}</div></div>`,MODE:'news',POS:'center',PHONE:'',TAG:esc(j.tag||'Notícia'),FS:'130px',TOP:'860px',L1:esc(j.l1),L2:esc(j.l2)};
for(const [k,v] of Object.entries(R))h=h.split('__'+k+'__').join(v);
const tmp=path.join(__dirname,'_tmp.html');fs.writeFileSync(tmp,h);
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350}});await p.goto('file://'+tmp);await p.waitForTimeout(600);
await p.screenshot({path:out,type:'jpeg',quality:90});await b.close();fs.unlinkSync(tmp);console.log(out)})();
