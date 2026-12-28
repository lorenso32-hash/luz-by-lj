// Client gallery. Photos and chapters come from the page's data file (window.GALLERY).
const G=window.GALLERY,$=s=>document.querySelector(s),el=(t,p={},...k)=>{const e=Object.assign(document.createElement(t),p);e.append(...k);return e};
const url=(p,t)=>`https://res.cloudinary.com/${G.cloud}/image/upload/${t}/${encodeURIComponent(p.id)}`;
const small=p=>url(p,'w_900,c_limit,f_auto,q_auto:good'),large=p=>url(p,'w_2400,c_limit,f_auto,q_auto:good'),original=p=>`https://lh3.googleusercontent.com/d/${p.d}=d`;
const all={};G.chapters.forEach(c=>c.photos.forEach((p,i)=>{p.key=c.key+'-'+p.k;p.chapter=c;p.n=i+1;all[p.key]=p}));
const clock=t=>{let[h,m]=t.split(':');return `${h%12||12}:${m} ${h<12?'AM':'PM'}`};
const span=c=>{const a=clock(c.photos[0].t),b=clock(c.photos.at(-1).t);return a===b?a:`${a} to ${b}`};
const label=p=>`${p.chapter.name}, photo ${p.n} of ${p.chapter.photos.length}, ${clock(p.t)}`;
const HEART='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 20.5S3.5 15.4 3.5 9.3A4.6 4.6 0 0 1 12 6.8a4.6 4.6 0 0 1 8.500 2.500c0 6.100-8.500 11.200-8.500 11.200z"/></svg>';
const GET='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4M7 10l5 5 5-5M12 15V3"/></svg>';
const say=m=>{const t=$('.toast');(box.open?box:document.body).append(t);t.textContent=m;t.hidden=false;clearTimeout(say.t);say.t=setTimeout(()=>t.hidden=true,3800)};

// Favorites live in this browser only. Sharing them makes a link.
let faves;try{faves=new Set(JSON.parse(localStorage.getItem(G.store)||'[]').filter(k=>all[k]))}catch{faves=new Set()}
const paintFaves=()=>{document.querySelectorAll('[data-heart]').forEach(b=>{const on=faves.has(b.dataset.heart);b.setAttribute('aria-pressed',on);b.setAttribute('aria-label',on?'Remove from favorites':'Add to favorites')});
  document.querySelectorAll('.fcount').forEach(e=>e.textContent=faves.size?` (${faves.size})`:'')};
const toggle=k=>{faves.has(k)?faves.delete(k):faves.add(k);try{localStorage.setItem(G.store,JSON.stringify([...faves]))}catch{}paintFaves()};

async function share(hash,title){
  const link=location.href.split('#')[0]+'#'+hash;
  if(navigator.share&&matchMedia('(pointer:coarse)').matches){try{await navigator.share({title,url:link})}catch{}return}
  try{await navigator.clipboard.writeText(link);say('Link copied')}catch{prompt('Copy this link:',link)}
}

// Save full-size files, straight from Google Drive (p.d = Drive file, p.f = file name, p.mb = size).
// Phones get the share sheet (Save Images) in small groups. Computers get one file, or a zip for several.
const phone=(()=>{try{return matchMedia('(pointer:coarse)').matches&&navigator.canShare&&navigator.canShare({files:[new File([''],'a.jpg',{type:'image/jpeg'})]})}catch{return false}})();
const fileName=p=>p.f,PHONE_MB=160,ZIP_MB=900;
const groups=(l,max)=>{const g=[[]];let mb=0;l.forEach(p=>{if(g.at(-1).length&&(mb+p.mb>max||g.at(-1).length===10&&max===PHONE_MB)){g.push([]);mb=0}g.at(-1).push(p);mb+=p.mb});return g};
const weight=l=>{const m=l.reduce((a,p)=>a+(p.mb||0),0);return m>=1000?(m/1000).toFixed(1)+' GB':Math.round(m)+' MB'};
async function grab(p){for(let i=0;;i++){try{const r=await fetch(original(p));if(!r.ok||/html/.test(r.headers.get('content-type')||''))throw 0;return await r.blob()}catch(e){if(i===2)throw e;await new Promise(r=>setTimeout(r,1200))}}}
const CRC=(()=>{const t=new Uint32Array(256);for(let n=0;n<256;n++){let c=n;for(let k=0;k<8;k++)c=c&1?0xEDB88320^(c>>>1):c>>>1;t[n]=c>>>0}return t})();
async function zip(list,progress){ // photos are already compressed, so they are stored as they are
  const parts=[],dir=[];let at=0;
  for(let i=0;i<list.length;i++){
    progress(i+1);const blob=await grab(list[i]),bytes=new Uint8Array(await blob.arrayBuffer()),name=new TextEncoder().encode(fileName(list[i]));
    let c=~0;for(let j=0;j<bytes.length;j++)c=CRC[(c^bytes[j])&255]^(c>>>8);c=~c>>>0;
    const[H,M]=list[i].t.split(':').map(Number),[Y,Mo,D]=G.date.split('-').map(Number);
    const head=(sig,central)=>{const v=new DataView(new ArrayBuffer(central?46:30));let o=0;const w=(n,x)=>{n===2?v.setUint16(o,x,true):v.setUint32(o,x,true);o+=n};
      w(4,sig);if(central)w(2,20);w(2,20);w(2,0x800);w(2,0);w(2,H<<11|M<<5);w(2,(Y-1980)<<9|Mo<<5|D);w(4,c);w(4,bytes.length);w(4,bytes.length);w(2,name.length);w(2,0);
      if(central){w(2,0);w(2,0);w(2,0);w(4,0);w(4,at)}return v.buffer};
    dir.push(head(0x02014b50,true),name);parts.push(head(0x04034b50,false),name,blob);at+=30+name.length+bytes.length;
  }
  const d=new Blob(dir),e=new DataView(new ArrayBuffer(22));e.setUint32(0,0x06054b50,true);e.setUint16(8,list.length,true);e.setUint16(10,list.length,true);e.setUint32(12,d.size,true);e.setUint32(16,at,true);
  return new Blob([...parts,d,e.buffer],{type:'application/zip'});
}
const drop=(href,name)=>{const a=el('a',{href,download:name});document.body.append(a);a.click();a.remove()};
const oops='That didn\u2019t load. Check your connection and try again.';
let ready=null;
async function save(list,btn){
  if(btn.disabled)return;const want=list.length;list=list.filter(p=>p.d);if(!list.length){say('The full-size copy isn\u2019t ready yet. Please check back soon.');return}
  if(list.length<want)say(`${want-list.length} of these aren\u2019t ready to download yet.`);
  const text=btn.dataset.text||btn.textContent;btn.dataset.text=text;
  if(!phone){
    if(list.length===1){drop(original(list[0]),fileName(list[0]));return}
    btn.disabled=true;const zips=groups(list,ZIP_MB),total=zips.length;let done=0;
    try{for(let z=0;z<total;z++){const b=await zip(zips[z],n=>btn.textContent=`Getting ${done+n} of ${list.length}`);done+=zips[z].length;
      const u=URL.createObjectURL(b);drop(u,`${G.file}-Favorites${total>1?`-${z+1}-of-${total}`:''}.zip`);setTimeout(()=>URL.revokeObjectURL(u),60000)}
      say(total>1?`Done. Your photos are in ${total} zip files.`:'Done. Check your Downloads folder.')}catch{say(oops)}
    btn.disabled=false;btn.textContent=text;return}
  const id=list.map(p=>p.key).join(),from=ready&&ready.id===id?ready.from:0;
  const part=groups(list.slice(from),PHONE_MB)[0];
  const finish=()=>{const n=from+part.length,more=groups(list.slice(n),PHONE_MB)[0].length;if(n>=list.length){ready=null;btn.textContent=text;return}ready={id,from:n,files:null};btn.textContent=more>1?`Next: ${n+1} to ${n+more} of ${list.length}`:`Next: ${n+1} of ${list.length}`};
  const send=async files=>{try{await navigator.share({files});return 'sent'}catch(e){return e.name==='NotAllowedError'?'tap':'closed'}};
  if(ready&&ready.id===id&&ready.files){if(await send(ready.files)==='sent')finish();return}
  btn.disabled=true;
  try{const files=[];for(const p of part){btn.textContent=list.length>1?`Getting ${from+files.length+1} of ${list.length}`:'Loading';files.push(new File([await grab(p)],fileName(p),{type:/png$/i.test(p.f)?'image/png':'image/jpeg'}))}
    ready={id,from,files};btn.disabled=false;btn.textContent=files.length>1?`Tap to save ${files.length}`:'Tap to save';
    if(await send(files)==='sent')finish();
  }catch{ready=null;btn.disabled=false;btn.textContent=text;say(oops)}
}
// Quick save: a high-quality JPEG, about the size of the Luz by LJ downloads, straight from Cloudinary. Phones get the share sheet.
const social=p=>url(p,'w_4096,h_4096,c_limit,f_jpg,q_95'),quickFiles=new Map();
function quickFile(p){ // kept as promises, so a tap during loading waits for the same download
  let f=quickFiles.get(p.key);if(f)return f;
  f=fetch(social(p)).then(async r=>{if(!r.ok)throw 0;return new File([await r.blob()],p.id.replace(/_[^_]+$/,'')+'.jpg',{type:'image/jpeg'})});
  quickFiles.set(p.key,f);f.catch(()=>quickFiles.delete(p.key));if(quickFiles.size>4)quickFiles.delete(quickFiles.keys().next().value);return f;
}
async function quickSave(p,btn){
  if(btn.getAttribute('aria-busy')==='true')return;btn.setAttribute('aria-busy','true');
  try{
    const f=await quickFile(p);
    if(phone){try{await navigator.share({files:[f]})}catch(e){if(e.name==='NotAllowedError')say('Ready. Tap save once more.')}}
    else{const u=URL.createObjectURL(f);drop(u,f.name);setTimeout(()=>URL.revokeObjectURL(u),60000);say('Saved to your downloads')}
  }catch{say(oops)}
  btn.removeAttribute('aria-busy');
}
// A set of photos as a short link: picks=ceremony:1.4,the-dance:17
const pack=l=>{const m={};l.forEach(p=>(m[p.chapter.key]??=[]).push(p.k));return 'picks='+Object.entries(m).map(([c,k])=>c+':'+k.join('.')).join(',')};
const unpack=s=>s.split(',').flatMap(x=>{const[c,k='']=x.split(':');return k.split('.').map(n=>all[c+'-'+n])}).filter(Boolean);

function photo(p,list){
  const im=el('img',{src:small(p),alt:label(p),loading:'lazy',decoding:'async',width:p.w,height:p.h});
  const b=el('button',{ariaLabel:'Open '+label(p)},im);b.onclick=()=>open(list,list.indexOf(p));
  const h=el('button',{className:'heart',innerHTML:HEART});h.dataset.heart=p.key;h.onclick=()=>{toggle(p.key);if(shown==='favorites')refresh=true,route()};
  const q=el('button',{className:'quick',innerHTML:GET+'Quick save',ariaLabel:'Quick save '+label(p)});q.onclick=()=>quickSave(p,q);
  const d=el('div',{className:'ph'},b,q,h);d.style.setProperty('--r',(p.w/p.h).toFixed(4));return d;
}

// Home
const first=G.chapters.find(c=>c.key===G.first),rest=G.chapters.filter(c=>c!==first);
$('#first-name').textContent=first.name;$('#first-time').textContent=span(first);
G.firstPicks.forEach((k,i)=>{const p=all[k];const b=el('button',{ariaLabel:'Open '+label(p)},el('img',{src:i?small(p):large(p),alt:'',loading:'lazy'}));b.onclick=()=>open(p.chapter.photos,p.chapter.photos.indexOf(p));$('.mosaic').append(b)});
$('#first-all').textContent=`See all ${first.photos.length} ceremony photos`;$('#first-all').href='#'+first.key;
rest.forEach(c=>$('.tiles').append(el('a',{href:'#'+c.key,className:'tile'},el('img',{src:small(all[c.cover]),alt:'',loading:'lazy'}),el('div',{},el('h3',{textContent:c.name}),el('span',{textContent:`${c.key===G.untimed?'':clock(c.photos[0].t)+', '}${c.photos.length} photos`})))));
const day=G.chapters.filter(c=>c.key!==G.untimed).flatMap(c=>c.photos).sort((a,b)=>a.t<b.t?-1:a.t>b.t?1:0);
$('#play-day').onclick=()=>open(day,0,true);

history.scrollRestoration='manual';
// Chapters, favorites and shared picks open from the address, so Back works and each has its own link
let homeY=0,shown='',refresh=false;
function list(title,sub,photos,key){
  $('#ctitle').textContent=title;$('#csub').textContent=sub;const acts=$('#cacts');acts.replaceChildren();
  if(photos.length){const pl=el('button',{className:'btn',textContent:'Play slideshow'});pl.onclick=()=>open(photos,0,true);acts.append(pl);
    if(key){const s=el('button',{className:'ghost',textContent:key==='favorites'?'Share this album':'Share this chapter'});s.onclick=()=>share(key==='favorites'?pack(photos):key,G.title+': '+title);acts.append(s)}
    if(key==='favorites'||!key){const d=el('button',{className:'ghost',textContent:(photos.length===1?'Download this photo':`Download these ${photos.length}`)+(photos.every(p=>p.d)?` (${weight(photos)})`:'')});d.onclick=()=>save(photos,d);acts.append(d)}}
  $('.grid').replaceChildren(...photos.map(p=>photo(p,photos)));
  $('.empty').hidden=photos.length>0;
  const nx=$('.nextup');nx.replaceChildren(el('a',{href:'#chapters',textContent:'All chapters'}));
  const i=G.chapters.findIndex(c=>c.key===key);if(i>=0){const n=G.chapters[(i+1)%G.chapters.length];nx.append(el('a',{href:'#'+n.key,textContent:'Next: '+n.name}))}
  paintFaves();
}
function route(){
  const h=decodeURIComponent(location.hash.slice(1)),c=G.chapters.find(c=>c.key===h),isList=c||h==='favorites'||h.startsWith('picks=');
  if(box.open)box.close();
  if(isList){
    if(!shown)homeY=scrollY;shown=h;
    if(c)list(c.name,`${c.key===G.untimed?'':span(c)+', '}${c.photos.length} photos`,c.photos,c.key);
    else if(h==='favorites'){const f=[...faves].map(k=>all[k]).sort((a,b)=>a.t<b.t?-1:a.t>b.t?1:0);list('Your favorites',f.length?`${f.length} ${f.length===1?'photo':'photos'}, saved on this device`:'',f,'favorites')}
    else{const f=unpack(h.slice(6));list('Favorites album',`${f.length} ${f.length===1?'photo':'photos'}`,f,'')}
    $('#home').hidden=true;$('#chapter').hidden=false;if(!refresh){scrollTo({top:0,behavior:'instant'});$('#ctitle').focus({preventScroll:true})}refresh=false;
  }else{const back=shown;shown='';$('#chapter').hidden=true;$('#home').hidden=false;
    if(back&&homeY)scrollTo({top:homeY,behavior:'instant'});else if(h==='chapters')$('#chapters').scrollIntoView({behavior:back?'instant':'smooth'})}
}

// Viewer and slideshow
const box=$('.viewer'),imgs=[...box.querySelectorAll('.stage img')];let set=[],at=0,front=0,timer=0,tick=0,lock=null;
const next=(n,d)=>(n+d+set.length)%set.length;
// Photos are kept loaded around the current one: light versions further out, sharp versions next door.
const kept=new Map(),settled=m=>m.complete&&m.naturalWidth>0;
function load(src){let m=kept.get(src);if(!m||(m.complete&&!m.naturalWidth)){m=new Image();m.decoding='async';m.src=src;kept.set(src,m)}return m}
const loaded=m=>m.decode?m.decode():new Promise((y,n)=>{if(settled(m))y();else{m.onload=y;m.onerror=n}});
function around(){
  const near=(from,to)=>{const l=[];for(let d=1;d<=Math.max(from,to);d++){if(d<=to)l.push(set[next(at,d)]);if(d<=from)l.push(set[next(at,-d)])}return l};
  const lights=near(2,6).map(small),sharps=near(1,2).map(large),want=new Set([small(set[at]),large(set[at]),...lights,...sharps]);
  kept.forEach((m,src)=>{if(!want.has(src)){if(!m.complete)m.src='';kept.delete(src)}});
  lights.forEach(load);return sharps;
}
function render(){
  const p=set[at],mine=++tick,sharps=around(),sharp=load(large(p)),quick=settled(sharp)?sharp:load(small(p));let shown=false;
  $('.where').textContent=`${clock(p.t)}, ${p.chapter.name}, ${at+1} of ${set.length}`;
  $('#vheart').dataset.heart=p.key;paintFaves();
  if(ready){ready=null}delete $('#vsave').dataset.text;$('#vsave').textContent='Save full size';$('#vsave').disabled=false;
  const show=src=>{if(mine!==tick)return;
    if(shown){imgs[front].src=src;return}
    shown=true;const back=imgs[1-front];back.src=src;back.alt=label(p);imgs[front].alt='';back.classList.remove('out');imgs[front].classList.add('out');front=1-front;
    if(box.classList.contains('playing')){clearTimeout(timer);timer=setTimeout(()=>{if(at===set.length-1){stop();return}go(1)},4200)}};
  if(quick!==sharp)loaded(quick).then(()=>{if(!shown)show(quick.src)},()=>{});
  loaded(sharp).then(()=>show(sharp.src),()=>{if(mine===tick&&!shown)loaded(quick).then(()=>{if(!shown)show(quick.src)},()=>show(sharp.src))})
    .then(()=>{if(mine!==tick)return;sharps.forEach(load)});
}
const go=d=>{at=next(at,d);render()};
async function play(){box.classList.add('playing');$('#vplay').textContent='Pause';try{lock=await navigator.wakeLock.request('screen')}catch{}clearTimeout(timer);timer=setTimeout(()=>go(1),4200)}
function stop(){clearTimeout(timer);box.classList.remove('playing');$('#vplay').textContent='Play';lock&&lock.release&&lock.release();lock=null}
function open(l,i,auto){set=l;at=i;imgs.forEach(m=>{m.removeAttribute('src');m.classList.add('out')});history.pushState({viewer:1},'');box.showModal();document.documentElement.style.overflow='hidden';if(auto)play();render()}
box.addEventListener('close',()=>{stop();tick++;kept.forEach(m=>{if(!m.complete)m.src=''});kept.clear();document.documentElement.style.overflow='';if(history.state&&history.state.viewer)history.back()});
addEventListener('popstate',()=>{if(box.open)box.close()});
addEventListener('hashchange',route);
$('#vprev').onclick=()=>go(-1);$('#vnext').onclick=()=>go(1);$('.viewer .shut').onclick=()=>box.close();
$('#vplay').onclick=()=>box.classList.contains('playing')?stop():play();
$('#vheart').innerHTML=HEART;$('#vheart').onclick=()=>toggle(set[at].key);
$('#vquick').innerHTML=GET+'Quick save';$('#vquick').onclick=e=>quickSave(set[at],e.currentTarget);$('#vshare').onclick=()=>share(pack([set[at]]),G.title);$('#vsave').onclick=e=>{stop();save([set[at]],e.currentTarget)};
box.onkeydown=e=>{if(e.key==='ArrowLeft')go(-1);if(e.key==='ArrowRight')go(1);if(e.key===' '&&e.target.tagName!=='BUTTON'){e.preventDefault();$('#vplay').click()}};
let sx=null,sy=0;const stage=$('.stage');
stage.addEventListener('touchstart',e=>{sx=e.touches.length===1?e.touches[0].clientX:null;sy=e.touches[0].clientY},{passive:true});
stage.addEventListener('touchend',e=>{if(sx===null||(window.visualViewport&&visualViewport.scale>1.05))return;const x=e.changedTouches[0].clientX-sx,y=e.changedTouches[0].clientY-sy;if(Math.abs(x)>45&&Math.abs(x)>Math.abs(y))go(x<0?1:-1);else if(y>110)box.close()},{passive:true});
if(G.downloadAll){const a=$('#dl-all');a.href=G.downloadAll;a.hidden=false}
if(history.state&&history.state.viewer)history.replaceState(null,'');
paintFaves();route();
