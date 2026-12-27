'use strict';
const cache=new Map();
let tool='browse', startMark=null;
const cacheKey=()=> 'cms-v1:'+location.pathname+':'+project.character;
function feedback(){
  const name=cacheKey();
  if(!cache.has(name)){
    let saved=[];
    try{saved=JSON.parse(localStorage.getItem(name)||'[]');}catch{}
    cache.set(name,new Map(saved.filter(e=>!project.reviews.some(r=>r.review_id===e.review_id))
      .map(e=>[key(e),e])));
  }
  return cache.get(name);
}
function persist(){
  try{localStorage.setItem(cacheKey(),JSON.stringify([...feedback().values()]));}
  catch{ text('msg','Storage unavailable. Export JSON before leaving.'); }
}
function edit(patch){
  const e={id:current.id,version:current.version,action:'note',note:'',marks:[],
    ...feedback().get(key(current)),...patch,review_id:crypto.randomUUID()};
  feedback().set(key(current),e);
  text('msg',e.action+' · '+feedback().size+' pending');
  persist();draw();
}
function bounds(){
  const r=frame.getBoundingClientRect(), img=$('primary');
  if(!img.naturalWidth||!r.width||!r.height)return;
  const scale=Math.min(r.width/img.naturalWidth,r.height/img.naturalHeight);
  const w=img.naturalWidth*scale,h=img.naturalHeight*scale;
  return {x:r.left+(r.width-w)/2,y:r.top+(r.height-h)/2,w,h};
}
function coords(e){
  const b=bounds();
  if(!b)return;
  const x=(e.clientX-b.x)/b.w,y=(e.clientY-b.y)/b.h;
  if(x>=0&&x<=1&&y>=0&&y<=1)return {x,y};
}
function draw(){
  const b=bounds(),layer=$('marks');
  layer.replaceChildren();
  if(!current||!b)return;
  const r=frame.getBoundingClientRect();
  Object.assign(layer.style,{left:100*(b.x-r.left)/r.width+'%',top:100*(b.y-r.top)/r.height+'%',
    width:100*b.w/r.width+'%',height:100*b.h/r.height+'%'});
  const record=feedback().get(key(current))||project.reviews.filter(e=>key(e)===key(current)).at(-1);
  for(const m of record?.marks||[]){
    const el=document.createElement('span');
    el.className=m.type;el.title=m.note;
    Object.assign(el.style,{left:100*m.x+'%',top:100*m.y+'%'});
    if(m.type==='rect'){el.style.width=100*m.w+'%';el.style.height=100*m.h+'%';}
    layer.append(el);
  }
}
function exportReview(){
  const blob=new Blob([JSON.stringify({schema_version:1,character_id:project.character,
    entries:[...feedback().values()]},null,2)],{type:'application/json'});
  const a=document.createElement('a');
  a.download=project.character+'_review_feedback.json';
  a.href=URL.createObjectURL(blob);a.click();setTimeout(()=>URL.revokeObjectURL(a.href),5000);
}
function importReview(data){
  if(data.character_id!==project.character||data.schema_version!==1||!Array.isArray(data.entries))throw Error('Wrong project');
  const ids=new Set(),keys=new Set();
  for(const e of data.entries){
    if(!items.some(a=>a.current&&a.id===e.id&&a.version===e.version)||
      !['note','pass','revise','reject','baseline'].includes(e.action)||typeof e.note!=='string'||
      typeof e.review_id!=='string'||!/^[a-z0-9][a-z0-9_-]{0,70}$/i.test(e.review_id)||
      !Array.isArray(e.marks)||ids.has(e.review_id)||keys.has(key(e)))throw Error('Invalid or stale entry');
    ids.add(e.review_id);keys.add(key(e));
    for(const m of e.marks){
      const rect=m.type==='rect';
      if((!rect&&m.type!=='point')||typeof (m.note??'')!=='string'||
        !(rect?[m.x,m.y,m.w,m.h]:[m.x,m.y]).every(n=>Number.isFinite(n)&&n>=0&&n<=1)||
        (rect&&(!m.w||!m.h||m.x+m.w>1.00000001||m.y+m.h>1.00000001)))throw Error('Invalid mark');
    }
  }
  for(const e of data.entries)feedback().set(key(e),e);
  persist();select(current);
}
function showReview(){
  tool='browse';startMark=null;
  const existing=feedback().get(key(current));
  const previous=project.reviews.filter(e=>key(e)===key(current)).at(-1);
  note('review','h4','REVIEW');
  const msg=note('review','p',(existing?.action||'')+' · '+feedback().size+' pending');
  msg.id='msg';
  const button=(s,fn)=>{const b=note('review','button',s);b.onclick=fn;return b;};
  if(previous)note('review','p','Saved · '+previous.action+' '+previous.note);
  if(current.current){
    for(const a of ['pass','baseline','revise','reject']){
      button(a==='baseline'?'Set S':a,()=>edit({action:a})).disabled=a==='reject'&&current.grade==='S';
    }
    const field=note('review','textarea','');
    field.placeholder='Note or label for next mark';field.value=existing?.note||'';
    field.oninput=()=>edit({note:field.value});
    for(const name of ['browse','point','rect']){
      button(name,()=>{tool=name;startMark=null;$('compare').selectedIndex=0;compare();text('msg','Tool · '+tool);});
    }
    button('Undo mark',()=>edit({marks:(feedback().get(key(current))?.marks||[]).slice(0,-1)}));
    button('Discard edit',()=>{feedback().delete(key(current));persist();select(current);});
  }
  button('Export JSON',exportReview);
  const file=document.createElement('input');file.type='file';file.accept='.json';file.hidden=true;
  file.onchange=async()=>{try{importReview(JSON.parse(await file.files[0].text()));}
    catch(e){text('msg',e.message);}};
  $('review').append(file);button('Import JSON',()=>file.click());
  draw();
}
screenBox.addEventListener('pointerdown',e=>{
  if(tool==='browse'||$('compare').selectedIndex||!current?.current)return;
  e.stopImmediatePropagation();startMark=coords(e);
  if(startMark)screenBox.setPointerCapture(e.pointerId);
},true);
screenBox.addEventListener('pointerup',e=>{
  if(!startMark)return;
  const a=startMark,b=coords(e);startMark=null;
  if(!b)return;
  let m={type:tool,...a,note:$('review').querySelector('textarea').value};
  if(tool==='rect'){
    m={...m,x:Math.min(a.x,b.x),y:Math.min(a.y,b.y),w:Math.abs(a.x-b.x),h:Math.abs(a.y-b.y)};
    if(!m.w||!m.h)return;
  }
  edit({marks:[...(feedback().get(key(current))?.marks||[]),m]});
},true);
screenBox.addEventListener('pointercancel',()=>startMark=null);
$('primary').onload=draw;
new ResizeObserver(draw).observe(frame);
chooseProject();
