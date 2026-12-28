// The cinematic layer for client galleries: journey, cursor sparks, living covers, reveals. Runs after gallery.js
(()=>{
const calm=matchMedia('(prefers-reduced-motion:reduce)').matches,mouse=matchMedia('(hover:hover) and (pointer:fine)').matches;
const J=document.querySelector('.journey'),sky=J.querySelector('.sky'),clockEl=J.querySelector('.tell b'),nameEl=J.querySelector('.tell span'),autoBtn=document.querySelector('#auto');
const clamp=(v,a=0,b=1)=>Math.min(b,Math.max(a,v)),ease=t=>t*t*(3-2*t),mins=t=>{const[h,m,s]=t.split(':').map(Number);return h*60+m+(s||0)/60};

// ---- Journey: each photo rises out of the dark at its own moment, comes toward you and passes by
const lanes=[[-.62,-.34],[.66,.2],[-.2,.62],[.52,-.56],[-.72,.3],[.14,-.66],[.74,-.1],[-.5,-.6]];
// Opening: the Hero turns from black and white to color while the logo grows over the middle, then both give way to the journey
const cover=document.querySelector('.cover'),tint=cover.querySelector('.tint'),coverIn=cover.querySelector('.cover-in'),credit=cover.querySelector('.credit'),mark=credit.querySelector('.mark'),steer=J.querySelector('.steer');
const vis=(e,on)=>{if(e.on!==on){e.on=on;e.style.visibility=on?'visible':'hidden'}};
let logoY=0,logoS=.4,topY=0,topS=.8,dip=0; // dip: how much smaller it gets while it passes between them

// where the small logo sits: between the date and the buttons if it fits, otherwise just above them
function place(){const w=mark.offsetWidth,h=mark.offsetHeight,c=cover.offsetHeight,W=innerWidth;logoS=W/c<.85?.52:.4;
  const box=coverIn.offsetTop,a=coverIn.firstElementChild,b=coverIn.lastElementChild,half=w*logoS/2+28,l=coverIn.offsetLeft;
  const fits=l+a.offsetLeft+a.offsetWidth<W/2-half&&l+b.offsetLeft>W/2+half;
  logoY=(fits?box+coverIn.offsetHeight:box-14)-h*logoS/2-c/2
  // where it ends up: the dark sky above the windshield, as big as fits there without touching the frame
  const tall=W/innerHeight<=1.25,frame=(dip=tall?.36:.16,tall)?.257*2796*Math.max(W/1290,c/2796):.357*1600*Math.max(W/2400,c/1600),pad=tall?22:16;
  topS=Math.min(1.12,(frame-pad-8)/(h*1.06));topY=frame-8-h*.56*topS-c/2}
const ink=credit.querySelector('.ink'),soft=[...credit.querySelectorAll('.soft')];
function intro(){const at=(a,b)=>calm?0:clamp((pos-a)/(b-a)),color=ease(at(.05,.75)),rise=ease(at(.55,1.6)),grow=ease(at(1.3,2)),away=at(2.2,3.3),gone=ease(at(3.1,3.85));
  vis(cover,gone<1);if(gone===1){credit.classList.add('off');vis(steer,true);return}
  cover.style.opacity=(1-gone).toFixed(3);tint.style.opacity=color.toFixed(3);
  const words=1-clamp(pos/.5);coverIn.style.opacity=words.toFixed(3);vis(coverIn,words>0);vis(steer,gone>.3);
  credit.classList.toggle('off',away===1);vis(credit,away<1);
  // the lines flare, then fade while they are still crisp, leaving a wide glow that dims last
  const up=(a,b)=>ease(clamp((away-a)/(b-a))),f=v=>v.toFixed(3);
  ink.style.opacity=f(1-up(.3,.62));soft[0].style.opacity=f(up(0,.32)*(1-up(.4,.78)));soft[1].style.opacity=f(up(.02,.34)*(1-up(.36,.7)));soft[2].style.opacity=f(up(.08,.5)*(1-up(.55,1)));
  const s=(logoS+(topS-logoS)*grow)*(1+away*.04)*(1-dip*Math.sin(Math.PI*rise));credit.style.transform=`translateY(${(logoY+(topY-logoY)*rise).toFixed(1)}px) scale(${s.toFixed(4)})`}
let u=5.1,lane=0;const stops=[];
// The photo marked as the opening is the color Hero itself, so it isn't repeated here
G.journey.forEach(([k,full,label,opening])=>{const p=all[k];if(!p||opening)return;if(full)u+=1.25;
  const d=document.createElement('div'),im=new Image();im.alt='';im.decoding='async';d.className='fly'+(full?' full':'');d.append(im);sky.insertBefore(d,sky.querySelector('.tell'));
  stops.push({p,label:label||p.chapter.name,full,d,im,u,lane:lanes[lane%lanes.length],t:mins(p.t)});if(!full)lane++;u+=full?1.95:.8});
const timed=stops,tell=J.querySelector('.tell');
const LEN=stops.at(-1).u+.55,PER=.4; // PER = screens of scrolling per step
let W=0,H=0,top=0,run=0,phoneish=false;
function measure(){const w=innerWidth,h=sky.offsetHeight;phoneish=w/h<.85;if(w!==W||Math.abs(h-H)>1){W=w;H=h;J.style.height=Math.round(H*(LEN*PER+1))+'px';
  stops.forEach(s=>{if(s.full)return;const r=s.p.w/s.p.h,size=phoneish?W*.8:Math.min(W*.44,H*.74),bw=r>1?size:size*.74;s.w=bw;s.h=bw/r;Object.assign(s.d.style,{width:s.w+'px',height:s.h+'px',marginLeft:-s.w/2+'px',marginTop:-s.h/2+'px'})});
  cv.width=W;cv.height=H}
  place();
  top=J.getBoundingClientRect().top+scrollY;run=J.offsetHeight-H}
// string lights
const cv=sky.querySelector('canvas'),cx=cv.getContext('2d');
const bulb=['#FFE0B0','#F7A9B6','#F4C6C0'].map(c=>{const b=document.createElement('canvas');b.width=b.height=64;const x=b.getContext('2d'),g=x.createRadialGradient(32,32,0,32,32,32);g.addColorStop(0,'#fff');g.addColorStop(.16,c);g.addColorStop(.42,c+'55');g.addColorStop(1,c+'00');x.fillStyle=g;x.fillRect(0,0,64,64);return b});
let sd=7;const rnd=()=>(sd=sd*16807%2147483647)/2147483647;
const bulbs=Array.from({length:mouse?54:30},(_,i)=>({a:rnd()*6.283,r:.25+rnd()*.95,z:rnd(),b:bulb[i%3],f:i*1.7}));
let live=false,pos=0,shownMin=0;
function draw(now){
  if(!live)return;requestAnimationFrame(draw);
  const goal=clamp((scrollY-top)/run)*LEN;pos+=(goal-pos)*.16;if(Math.abs(goal-pos)<.0005||Math.abs(goal-pos)>5)pos=goal;
  cx.globalCompositeOperation='source-over';cx.clearRect(0,0,W,H);
  cx.globalCompositeOperation='lighter';
  for(const q of bulbs){const z=(q.z+pos*.052+now*.0000085)%1,e=z*z,x=W/2+Math.cos(q.a)*q.r*W*(.18+e*1.35),y=H/2+Math.sin(q.a)*q.r*H*(.18+e*1.35),s=7+e*84;
    cx.globalAlpha=clamp(z*4)*clamp((1-z)*5)*(.6+.3*Math.sin(now*.0011+q.f));cx.drawImage(q.b,x-s/2,y-s/2,s,s)}
  cx.globalAlpha=1;
  intro();
  stops.forEach((s,i)=>{
    const span=s.full?2.9:3.1,q=(pos-(s.u-(s.full?1.15:1.35)))/span;
    if(q>-1.6&&q<1.3&&!s.asked){s.asked=true;s.im.src=s.full?large(s.p):fit(s.p,s.w)}
    if(q<=0||(q>=1&&i<stops.length-1)){if(s.on){s.on=false;s.d.style.visibility='hidden'}return}
    if(!s.on){s.on=true;s.d.style.visibility='visible'}
    if(s.full){const g=ease(clamp(q/.42)),z=.16+.84*g,hold=clamp((q-.42)/.58);
      s.d.style.opacity=clamp(q/.12)*(i===stops.length-1?1:1-ease(clamp((q-.8)/.2)));s.d.style.transform=`scale(${(z*(1+hold*.07)).toFixed(4)})`;s.d.style.zIndex=300+i;
    }else{const z=.3*Math.exp(q*1.75),k=(z-.12)*(phoneish?.74:.7);
      s.d.style.opacity=clamp(q/.16)*(1-ease(clamp((q-.74)/.24)));
      s.d.style.transform=`translate3d(${(s.lane[0]*W*k).toFixed(1)}px,${(s.lane[1]*H*k*(phoneish?.92:.86)).toFixed(1)}px,0) scale(${z.toFixed(4)})`;s.d.style.zIndex=300+i;}
  });
  // clock and chapter follow the photo nearest its moment
  tell.style.opacity=clamp((pos-timed[0].u+.9)/.4).toFixed(2);
  let a=timed[0],b=timed[0];for(const s of timed){if(s.u<=pos+.15)a=s;if(s.u>pos+.15){b=s;break}b=s}
  const f=a===b?1:clamp((pos+.15-a.u)/(b.u-a.u)),m=a.t+(b.t-a.t)*ease(f);shownMin+=(m-shownMin)*(Math.abs(m-shownMin)>90?1:.2);
  const mm=Math.round(shownMin),txt=`${(Math.floor(mm/60)%12)||12}:${String(mm%60).padStart(2,'0')} ${mm<720?'AM':'PM'}`;if(clockEl.textContent!==txt)clockEl.textContent=txt;
  const nm=(f>.55?b:a).label;if(nameEl.textContent!==nm)nameEl.textContent=nm;
}
// ---- Hands-free ride: scrolls by itself, stops the moment they touch anything
let riding=0,ry=0,last=0;
const ride=on=>{riding=on;autoBtn.textContent=on?'Pause':'Keep going';if(on){ry=scrollY;last=0;requestAnimationFrame(roll)}};
function roll(t){if(!riding)return;if(document.querySelector('#home').hidden){ride(0);return}if(last){ry+=Math.min(50,t-last)/1000*run/78;scrollTo({top:ry,behavior:'instant'})}last=t;if(ry>=top+run){ride(0);document.querySelector('#chapters').scrollIntoView({behavior:'smooth'});return}requestAnimationFrame(roll)}
addEventListener('hashchange',()=>{if(riding)ride(0)});
['wheel','touchstart','pointerdown','keydown'].forEach(e=>addEventListener(e,ev=>{if(riding&&!(ev.target.closest&&ev.target.closest('#auto,#begin')))ride(0)},{passive:true}));
autoBtn.onclick=()=>ride(riding?0:1);
document.querySelector('#begin').onclick=()=>{if(calm){location.hash='chapters';return}measure();ride(1)};
document.querySelectorAll('a[href="#chapters"]').forEach(a=>a.addEventListener('click',()=>{riding=0;
  if(!document.querySelector('#home').hidden){const c=document.querySelector('#chapters');requestAnimationFrame(()=>c.scrollIntoView({behavior:'instant'}))}}));
if(calm){place();intro();addEventListener('resize',()=>{place();intro()});document.fonts&&document.fonts.ready.then(()=>{place();intro()})}
if(!calm){
  new IntersectionObserver(e=>{const on=e[0].isIntersecting;if(on&&!live){measure();live=true;requestAnimationFrame(draw)}live=on&&live||on},{rootMargin:'40% 0px'}).observe(J);
  measure();addEventListener('resize',measure);new ResizeObserver(()=>{if(!document.querySelector('#home').hidden)measure()}).observe(document.querySelector('#home'));
  document.fonts&&document.fonts.ready.then(measure);
}

// ---- Reveals: photos lift out of the dark as they arrive
if(!calm){
  const io=new IntersectionObserver(es=>{let n=0;es.forEach(e=>{if(!e.isIntersecting)return;const x=e.target;io.unobserve(x);setTimeout(()=>{x.classList.add('come');x.classList.remove('wait');setTimeout(()=>x.classList.remove('come'),1500)},Math.min(n++,5)*90)})},{rootMargin:'0px 0px -6% 0px'});
  const prep=l=>l.forEach(x=>{x.classList.add('wait');io.observe(x)});
  prep([...document.querySelectorAll('.mosaic button,.tile')]);
  new MutationObserver(ms=>{const l=ms.flatMap(m=>[...m.addedNodes]).filter(n=>n.classList&&n.classList.contains('ph'));if(l.length)prep(l)}).observe(document.querySelector('.grid'),{childList:true});
  if(document.querySelector('.grid').children.length)prep([...document.querySelectorAll('.ph')]);
}

// ---- Living covers: a chapter plays a few of its photos while the cursor rests on it
const tiles=[...document.querySelectorAll('.tile')];
if(mouse&&!calm)tiles.forEach(t=>{const c=G.chapters.find(c=>'#'+c.key===t.getAttribute('href')),base=t.querySelector('img'),wide=c.photos.filter(p=>p.w>p.h&&p.key!==c.cover),m=Math.min(4,wide.length),pick=Array.from({length:m},(_,i)=>wide[Math.floor((i+.5)*wide.length/m)]);
  pick.splice(1,0,...(G.bwCovers[c.key]||[]).map(k=>all[k]).filter(Boolean));const n=pick.length;
  if(!n)return;const over=new Image();over.alt='';over.className='next';base.after(over);let timer=0,i=0;
  const step=()=>{const im=new Image();const p=pick[i++%n];im.src=fit(p,Math.max(t.offsetWidth,t.offsetHeight*p.w/p.h));im.decode().then(()=>{if(!timer)return;over.classList.remove('on');timer=setTimeout(()=>{if(!timer)return;over.src=im.src;over.classList.add('on');timer=setTimeout(step,2300)},over.src?900:0)}).catch(()=>{})};
  t.addEventListener('mouseenter',()=>{clearTimeout(timer);timer=setTimeout(step,650)});
  t.addEventListener('mouseleave',()=>{clearTimeout(timer);timer=0;over.classList.remove('on')})});
// On phones the cover nearest the middle of the screen lights up
if(!mouse&&!calm){const io=new IntersectionObserver(es=>es.forEach(e=>e.target.classList.toggle('lit',e.isIntersecting)),{rootMargin:'-42% 0px -42% 0px'});tiles.forEach(t=>io.observe(t))}

// ---- Sparks behind the cursor
if(mouse&&!calm){let lx=0,ly=0,lt=0;const cols=['#EBDAB0','#E7B7A8','#FFE7B0'];
  addEventListener('mousemove',e=>{const n=performance.now();if(n-lt<34||Math.hypot(e.clientX-lx,e.clientY-ly)<13||document.querySelector('dialog[open]'))return;lt=n;lx=e.clientX;ly=e.clientY;
    const s=document.createElement('i');s.className='spark';s.style.cssText=`--x:${lx}px;--y:${ly}px;--dx:${(Math.random()*26-13).toFixed(0)}px;--c:${cols[Math.random()*3|0]}`;document.body.append(s);s.onanimationend=()=>s.remove()},{passive:true})}
})();
