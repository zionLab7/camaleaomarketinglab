import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
const root=path.resolve(process.argv[2]||'.');
const brand=JSON.parse(fs.readFileSync(path.join(root,'brand.json'),'utf8'));
const items=JSON.parse(fs.readFileSync(path.join(root,'content.json'),'utf8'));
const e=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const logo=`<div class="logo"><img src="assets/${e(brand.render_logo)}" alt="${e(brand.name)}"></div>`;
const pin='<svg viewBox="0 0 80 100" aria-hidden="true"><path d="M40 93C29 77 9 57 9 37a31 31 0 0 1 62 0c0 20-20 40-31 56Z" fill="none" stroke="currentColor" stroke-width="5"/><circle cx="40" cy="36" r="11" fill="none" stroke="currentColor" stroke-width="5"/></svg>';
const arrow='<svg viewBox="0 0 80 80" aria-hidden="true"><path d="M12 40h52M45 19l21 21-21 21" fill="none" stroke="currentColor" stroke-width="4"/></svg>';
let css=`
*{box-sizing:border-box}html,body{margin:0;background:#fff9f5;color:#3a0927;font-family:Montserrat,Arial,sans-serif}body{width:1080px;height:1350px} .art{width:1080px;height:1350px;position:relative;overflow:hidden;background:#fff9f5;padding:66px 78px;color:#3a0927}h1,h2,p{margin:0} .eyebrow{font-size:22px;letter-spacing:3px;font-weight:650;line-height:1.6}h1{font-size:82px;letter-spacing:-4px;line-height:1.05;font-weight:750;max-width:910px;margin-top:50px}h2{font-size:48px;letter-spacing:-1.7px;line-height:1.14}.body{font-size:32px;line-height:1.5;max-width:850px;margin-top:42px;font-weight:450}.accent{font-size:35px;line-height:1.3;font-weight:600;margin-top:30px;max-width:860px}.small{font-size:23px;line-height:1.45;max-width:850px}.logo{position:relative;width:225px;height:96px;overflow:hidden;flex-shrink:0}.logo img{position:absolute;width:250px;height:250px;left:-12px;top:-76px}.footer{background:#fff9f5;position:absolute;bottom:55px;left:78px;right:78px;display:flex;align-items:center;justify-content:space-between;gap:24px;border-top:1px solid #3a092730;padding-top:26px}.page{font-size:21px;font-weight:600;letter-spacing:1.5px}.footer .signature{font-size:20px;font-weight:550}.dark{background:#3a0927;color:#fff9f5}.dark .footer{background:#3a0927;border-color:#ffffff40}.dark .logo{background:#fff9f5;border-radius:9px}.dark .logo img{top:-63px}.hero-image{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}.photo .shade{position:absolute;inset:0;background:linear-gradient(180deg,#28061fea 0%,#28061f65 42%,#160b1470 75%,#26071ef2 100%)}.photo .copy{position:relative;height:100%}.photo h1{font-size:91px;max-width:890px;margin-top:78px}.photo .accent{color:#ffc37d;font-size:35px;max-width:700px}.photo .small{position:absolute;bottom:190px;width:650px}.photo .image-credit{position:absolute;right:70px;bottom:210px;font-size:16px;writing-mode:vertical-rl;letter-spacing:1px;color:#fff9f5b0}.quote{background:#f3e5df}.quote:before{content:'“';position:absolute;font-size:900px;font-weight:750;line-height:1;right:-60px;top:40px;color:#e7d1c8}.quote>*{position:relative}.quote>.footer{position:absolute}.quote h1{font-size:113px;margin-top:185px;max-width:820px}.quote .body{max-width:780px;margin-top:60px}.note{font-size:25px;line-height:1.4;margin-top:55px;padding-left:25px;border-left:5px solid #f68f1d;max-width:830px;font-weight:550}.steps h1{max-width:790px}.step-list{margin-top:90px}.step{display:flex;gap:32px;padding:29px 0;border-top:1px solid #3a092730}.step-num{font-size:30px;padding-top:4px;color:#9d4415;min-width:56px}.step h2{font-size:41px}.step p{font-size:29px;line-height:1.45;margin-top:15px;max-width:690px}.statement h1{font-size:77px;max-width:840px}.statement .accent{font-size:53px;color:#ffc37d;margin-top:70px}.statement .body{font-size:30px;margin-top:55px;color:#f1dfe8}.statement .orbit{position:absolute;width:510px;height:510px;border:2px solid #f68f1d55;border-radius:50%;bottom:-180px;right:-190px}.cta h1{font-size:83px;max-width:850px;margin-top:100px}.cta .accent{font-size:40px;color:#913914;margin-top:65px}.cta .body{max-width:830px}.cta .cta-row{position:absolute;left:78px;bottom:240px;display:flex;align-items:center;gap:24px;font-size:27px;font-weight:600}.round-arrow{width:82px;height:82px;border:2px solid #3a0927;border-radius:50%;padding:16px;display:block}.road .hero-image{object-fit:contain;top:365px;height:870px}.road .copy{position:relative;z-index:1}.road h1{font-size:79px;max-width:880px;margin-top:43px}.road .accent{max-width:640px;font-size:29px;margin-top:25px}.road:after{content:'';position:absolute;left:0;right:0;bottom:0;height:140px;background:linear-gradient(transparent,#fff9f5)}.road .footer{z-index:2;background:#fff9f5}.question h1{font-size:80px;max-width:850px;margin-top:210px}.question .big-num{position:absolute;right:70px;top:110px;font-weight:800;font-size:180px;line-height:1;letter-spacing:-16px;color:#f68f1d}.question .body{margin-top:65px;font-size:34px}.question .note{margin-top:75px}.road-post .hero-image{top:345px;height:880px;object-fit:contain}.road-post .copy{position:relative;z-index:1;height:100%}.road-post h1{font-size:76px;max-width:880px;margin-top:38px}.road-post .accent{font-size:34px;margin-top:25px}.road-post .footer{background:#fff9f5}.road-post .small{position:absolute;left:0;bottom:160px;font-size:23px;font-weight:550;padding:16px 20px;background:#fff9f5e8;z-index:1}.local{background:#f68f1d}.local h1{font-size:100px;max-width:900px;margin-top:75px}.locations{margin-top:85px;display:grid;gap:20px}.location{background:#fff9f5;padding:30px 36px;display:flex;gap:30px;align-items:center;border-radius:4px}.location svg{width:52px;height:68px;flex-shrink:0}.location h2{font-size:42px}.location p{font-size:27px;margin-top:10px;font-weight:500}.local .small{margin-top:42px;font-size:25px}.local .route-line{position:absolute;right:-80px;top:-100px;width:400px;height:400px;border:2px solid #3a092740;border-radius:50%;pointer-events:none}.local .footer{border-color:#3a092760}.local .logo{background:#fff9f5;border-radius:9px}.logo{height:106px}.logo img{width:226px;height:226px;left:0;top:-63px}
`;
const paint=sheet=>sheet.replace(/#[0-9a-f]{6}/gi,hex=>{
  if(['#3a0927','#160b14','#26061e','#26071e','#28061f','#913914','#9d4415','#ae4c0c'].includes(hex))return brand.primary;
  if(['#f68f1d','#ffc37d'].includes(hex))return brand.accent;
  if(['#fff9f5','#e7d1c8','#f1dfe8','#f3e5df','#f4dce7'].includes(hex))return brand.background;
  return hex;
});
css=paint(css);
css+=' .logo{width:250px;height:110px;overflow:hidden}.logo img{position:static;width:100%;height:100%;object-fit:contain}';
css+=`
.art.compact .copy h1{font-size:68px;line-height:1.04}
.art.display .copy h1{font-size:96px;line-height:1.02;letter-spacing:-3px}
.art.center:not(.photo):not(.road):not(.road-post):not(.steps):not(.local) .copy{text-align:center}
.art.center:not(.photo):not(.road):not(.road-post) .copy p{margin-inline:auto}
.art.quiet .orbit{display:none}
.art.quiet .eyebrow{letter-spacing:4px}
.art.graphic:before{content:"";position:absolute;left:0;top:0;bottom:0;width:18px;background:${brand.accent}}
.art.graphic .copy .eyebrow{border-left:12px solid ${brand.accent};padding-left:22px}
.art.contrast .copy h1{font-weight:900}
.art .copy h1,.art .copy p{text-wrap:pretty;overflow-wrap:anywhere}`;
fs.writeFileSync(path.join(root,'art.css'),css);
function art(item,s,i){
 const plan=item.composition||{};
 const design=[plan.rhythm,plan.mood,plan.align].filter(x=>['compact','balanced','display','contrast','quiet','graphic','start','center'].includes(x)).join(' ');
 const dark=['photo','statement'].includes(s.layout);let body='';
 if(s.image&&['photo','road','road-post'].includes(s.layout))body+=`<img class="hero-image" src="assets/${e(s.image)}" alt="${e(item.alt)}">`;
 if(s.layout==='photo')body+='<div class="shade"></div>';
 if(s.number&&s.layout==='question')body+=`<div class="big-num">${e(s.number)}</div>`;
 body+=`<div class="copy"><div class="eyebrow">${e(s.eyebrow)}</div><h1>${e(s.title)}</h1>${s.accent?`<p class="accent">${e(s.accent)}</p>`:''}${s.body?`<p class="body">${e(s.body)}</p>`:''}`;
 if(s.layout==='steps')body+=`<div class="step-list">${s.items.map((x,n)=>`<div class="step"><span class="step-num">0${n+1}</span><div><h2>${e(x[0])}</h2><p>${e(x[1])}</p></div></div>`).join('')}</div>`;
 if(s.layout==='local')body+=`<div class="route-line"></div><div class="locations">${s.items.map(x=>`<div class="location">${pin}<div><h2>${e(x[0])}</h2><p>${e(x[1])}</p></div></div>`).join('')}</div>`;
 if(s.note)body+=`<p class="note">${e(s.note)}</p>`;
 if(s.small&&s.layout!=='cta')body+=`<p class="small">${e(s.small)}</p>`;
 body+='</div>';
 if(s.layout==='statement')body+='<div class="orbit"></div>';
 if(s.layout==='cta')body+=`<div class="cta-row"><span class="round-arrow">${arrow}</span><span>${e(s.small)}</span></div>`;
 if(s.layout==='photo'&&!brand.photos?.includes(s.image))body+='<span class="image-credit">ILUSTRAÇÃO</span>';
 body+=`<footer class="footer">${logo}<span class="signature">${e(brand.instagram||brand.name)}</span><span class="page">${String(i+1).padStart(2,'0')} / ${String(item.slides.length).padStart(2,'0')}</span></footer>`;
 return `<!doctype html><html lang="pt-BR"><meta charset="UTF-8"><title>${e(item.title)}</title><link rel="stylesheet" href="art.css"><body><article class="art ${design} ${e(s.layout)} ${dark?'dark':''}">${body}</article></body></html>`;
}
for(const item of items.filter(x=>x.slides))for(let i=0;i<item.slides.length;i++)fs.writeFileSync(path.join(root,`${item.id}-${i+1}.html`),art(item,item.slides[i],i));
// Seekable, finite multi-scene timelines. All assets remain local.
const motionCss=css+paint(`body{width:1080px;height:1920px}#root{position:relative;width:100%;height:100%;overflow:hidden}.clip{position:absolute;inset:0}.scene{position:absolute;inset:0;overflow:hidden;background:#fff9f5;color:#3a0927;padding:220px 100px 340px}.scene .eyebrow{font-size:23px;letter-spacing:3px}.scene h1{font-size:101px;line-height:1.04;letter-spacing:-4px;margin-top:90px;max-width:860px}.scene .sub{font-size:38px;line-height:1.35;max-width:830px;margin-top:55px;font-weight:500}.scene .brand{position:absolute;left:100px;bottom:315px}.scene.fear,.scene.photo,.scene.words,.scene.cta{background:#3a0927;color:#fff9f5}.scene.fear h1{font-size:151px;margin-top:185px}.scene.photo .hero-image{object-fit:cover}.scene.photo .veil{position:absolute;inset:0;background:linear-gradient(#26061eed,#26061e80 70%,#26061eef)}.scene.photo .inner{position:relative}.scene.photo h1{font-size:105px}.scene.words h1{font-size:114px;line-height:1.18;max-width:800px;margin-top:140px}.scene.words .sub{font-size:35px;color:#f4dce7}.scene.words .rule{position:absolute;left:100px;top:1110px;width:700px;height:10px;background:#f68f1d;transform-origin:left}.scene.road>.hero-road{position:absolute;width:100%;height:1240px;object-fit:cover;bottom:220px;left:0}.scene.road .inner{position:relative}.scene.road h1{font-size:97px;margin-top:60px}.scene.road .sub{background:#fff9f5ec;padding:20px 24px;font-size:32px;max-width:800px;margin-top:50px}.scene.cta h1{font-size:106px;margin-top:180px}.scene.cta .sub{color:#ffc37d;font-size:35px}.scene.cta .round-arrow{border-color:#f68f1d;color:#f68f1d;width:116px;height:116px;margin-top:80px;padding:25px}.scene .logo{background:#fff9f5;border-radius:8px}.scene.count{background:#f68f1d}.scene.count h1{font-size:106px;margin-top:120px}.scene.count .giant{position:absolute;right:100px;bottom:340px;font-size:610px;letter-spacing:-45px;line-height:1;font-weight:800;color:#3a0927}.scene.question .num{font-size:220px;line-height:1;font-weight:800;letter-spacing:-15px;color:#ae4c0c;margin-top:70px}.scene.question h1{font-size:84px;margin-top:35px}.scene.question .sub{font-size:34px;margin-top:32px}.scene .progress{position:absolute;left:100px;top:1430px;right:100px;height:8px;background:#3a092720}.scene .progress span{display:block;height:100%;background:#3a0927;width:100%;transform-origin:left}.scene .asset-credit{position:absolute;right:100px;bottom:315px;font-size:17px;letter-spacing:1px;color:#fff9f5a0}.scene.road .asset-credit{color:#3a0927}.scene.fear .dot{position:absolute;right:120px;top:1080px;width:170px;height:170px;background:#f68f1d;border-radius:50%}`);
for(const item of items.filter(x=>x.format==='reel')){
 let scenes=''; const anim=[];
 item.scenes.forEach((s,i)=>{
   const id=`s${i}`;let b='';
   if(s.type==='photo')b+=`<img class="hero-image" src="assets/${e(s.image||'orbit.svg')}" alt="Imagem ilustrativa"><div class="veil"></div>`;
   if(s.type==='road')b+=`<img class="hero-road" src="assets/${e(s.image||'orbit.svg')}" alt="Imagem ilustrativa">`;
   b+=`<div class="inner"><p class="eyebrow">${e(s.eyebrow)}</p>${s.number?`<p class="num">${e(s.number)}</p>`:''}<h1>${e(s.title)}</h1><p class="sub">${e(s.sub)}</p>${s.type==='cta'?`<div class="round-arrow">${arrow}</div>`:''}</div>`;
   if(s.type==='fear')b+='<div class="dot"></div>';
   if(s.type==='count')b+='<div class="giant">'+e(s.number)+'</div>';
   if(s.type==='words')b+='<div class="rule"></div>';
   if(s.type==='question')b+='<div class="progress"><span></span></div>';
   b+=`<div class="brand">${logo}</div>`;
   if(['road','photo'].includes(s.type)&&!brand.photos?.includes(s.image))b+='<span class="asset-credit">ILUSTRAÇÃO</span>';
   scenes+=`<div id="${id}-clip" class="clip" data-start="${s.start}" data-duration="${s.duration}" data-track-index="0"><section id="${id}" class="scene ${s.type}">${b}</section></div>`;
   anim.push(`tl.fromTo('#${id} .eyebrow',{opacity:0,y:18},{opacity:1,y:0,duration:.35},${s.start});tl.fromTo('#${id} h1',{opacity:0,y:65},{opacity:1,y:0,duration:.65,ease:'power3.out'},${s.start+.12});tl.fromTo('#${id} .sub',{opacity:0,y:28},{opacity:1,y:0,duration:.5},${s.start+.5});`);
   if(s.type==='question')anim.push(`tl.fromTo('#${id} .num',{x:120,opacity:0},{x:0,opacity:1,duration:.6,ease:'power3.out'},${s.start});tl.fromTo('#${id} .progress span',{scaleX:0},{scaleX:1,duration:${s.duration},ease:'none'},${s.start});`);
   if(s.type==='fear')anim.push(`tl.fromTo('#${id} .dot',{scale:.2,opacity:0},{scale:1,opacity:1,duration:.65,ease:'back.out(1.4)'},${s.start+.7});tl.to('#${id} .dot',{scale:.85,duration:.4,yoyo:true,repeat:3},${s.start+1.4});`);
   if(s.type==='count')anim.push(`tl.fromTo('#${id} .giant',{y:180,opacity:0},{y:0,opacity:1,duration:.8,ease:'power4.out'},${s.start+.3});`);
   if(s.type==='words')anim.push(`tl.fromTo('#${id} .rule',{scaleX:0},{scaleX:1,duration:.9,ease:'power3.out'},${s.start+.4});`);
   if(s.type==='road')anim.push(`tl.fromTo('#${id} .hero-road',{y:90},{y:0,duration:${s.duration},ease:'power1.out'},${s.start});`);
   if(s.type==='cta')anim.push(`tl.fromTo('#${id} .round-arrow',{x:-40,opacity:0},{x:0,opacity:1,duration:.6},${s.start+.7});`);
 });
 const html=`<!doctype html><html lang="pt-BR"><head><meta charset="UTF-8"><title>${e(item.title)}</title><style>${motionCss}</style><script src="node_modules/gsap/dist/gsap.min.js"></script></head><body><div id="root" data-composition-id="${item.id}" data-width="1080" data-height="1920" data-duration="${item.duration}" data-fps="30">${scenes}<audio id="${item.id}-music" class="clip" src="assets/trilha-original.wav" data-start="0" data-duration="${item.duration}" data-track-index="1" data-volume="1"></audio></div><script>const tl=gsap.timeline({paused:true});${anim.join('\n')}window.__timelines=window.__timelines||{};window.__timelines['${item.id}']=tl;</script></body></html>`;
 fs.writeFileSync(path.join(root,`${item.id}.html`),html);
}

console.log('Composições da marca geradas.');
