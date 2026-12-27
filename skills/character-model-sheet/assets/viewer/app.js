'use strict';
const $ = id => document.getElementById(id);
const text = (id, value) => $(id).textContent = value;
const label = a => a.id+' · '+a.title+' v'+a.version;
const option = (s, name, value) => $(s).add(new Option(name, value));
let project, items, shown, current, sequence, zoom=1, dx=0, dy=0, drag;
const screenBox=$('screen'), frame=$('frame');
const key=a=>a.id+'@'+a.version;
const rank=a=>a.detail??0;
function note(parent,tag,value){
  const el=document.createElement(tag);
  el.textContent=value;
  $(parent).append(el);
  return el;
}
function chooseProject(){
  project=projects[+$('cast').value];
  items=project.items;
  text('stats', 'Round '+project.round+' · '+project.lifetime_used+' generated · '+project.remaining+
       ' left · '+project.accepted+' usable · Coverage '+(project.coverage==null?'—':Math.round(project.coverage*100)+'%'));
  text('other','');
  items.forEach((a,i)=>option('other',label(a),i));
  refresh();
}
function refresh(){
  shown=items.filter(a=>$('all').checked||(a.current&&!a.flag&&'SAB'.includes(a.grade)));
  shown.sort((a,b)=>a.category.localeCompare(b.category)||rank(a)-rank(b)||
    a.group.localeCompare(b.group)||(a.angle??999)-(b.angle??999));
  text('list','');
  let last='';
  for(const a of shown){
    if(a.category!==last)note('list','h4',last=a.category);
    const b=note('list','button',a.title+' · '+a.grade);
    const thumb=new Image();
    thumb.loading='lazy';thumb.src=a.url;thumb.alt='';b.prepend(thumb);
    b.dataset.key=key(a);
    b.onclick=()=>select(a);
  }
  select(shown[0]);
  const flagged=items.filter(a=>a.current&&a.flag).length;
  if(flagged)note('list','p',flagged+' flagged · include history to inspect');
}
function select(a){
  current=a;
  for(const id of ['angle','badge','title','description','notes','review','marks'])text(id,'');
  $('primary').removeAttribute('src');
  $('compare').selectedIndex=0;
  fit();
  if(!a){text('title','No items in this filter');return;}
  sequence=shown.filter(b=>b.current&&b.category===a.category&&b.group===a.group&&b.angle!=null)
    .sort((a,b)=>a.angle-b.angle);
  if(!a.current||a.angle==null)sequence=[a];
  document.querySelectorAll('#list button').forEach(b=>b.classList.toggle('on',b.dataset.key===key(a)));
  $('primary').src=a.url;$('primary').alt=a.title;
  const same=items.find(b=>b!==a&&b.id===a.id);
  $('other').value=items.indexOf(same||items.find(b=>b!==a)||a);
  const expected=['head','body'].includes(a.category)&&a.angle!=null&&sequence.length>1;
  const missing=expected?[0,45,90,135,180,225,270,315].filter(v=>!sequence.some(b=>b.angle===v)):[];
  text('angle',a.angle==null?'Detail':a.angle+'° · '+sequence.length+' views'+(missing.length?' · Missing '+missing.join(', '):''));
  text('badge',a.grade+' / '+key(a)+(a.current?'':' · History'));
  text('title',a.title);text('description',a.description);
  for(const name of ['notes','physics','sources','related']){
    if(!a[name]?.length)continue;
    note('notes','h4',name.toUpperCase());
    for(const line of a[name]){
      const target=name==='related'&&items.find(b=>b.current&&b.id===line);
      if(target)note('notes','button',target.title).onclick=()=>select(target);
      else note('notes','p',line);
    }
  }
  if(a.reason)note('notes','p',a.reason);
  if(typeof showReview==='function')showReview();
}
function step(n){
  if(!current)return;
  const group=sequence.length>1?sequence:shown;
  select(group[(group.indexOf(current)+n+group.length)%group.length]);
}
function transform(){
  frame.style.transform='translate('+dx+'px,'+dy+'px) scale('+zoom+')';
}
function compare(){
  const mode=$('compare').selectedIndex;
  screenBox.classList.toggle('pair',mode===1);
  $('secondary').hidden=!mode;
  $('cut').hidden=mode!==2;
  $('other').disabled=!mode;
  if(mode&&items.length)$('secondary').src=items[+$('other').value].url;
  $('secondary').style.clipPath=mode===2?'inset(0 0 0 '+$('cut').value+'%)':'none';
}
function fit(){zoom=1;dx=dy=0;transform();compare();}
$('cast').onchange=chooseProject;
$('all').onchange=refresh;
$('nav').onclick=()=>document.body.classList.toggle('nonav');
$('info').onclick=()=>document.body.classList.toggle('noinfo');
$('prev').onclick=()=>step(-1);$('next').onclick=()=>step(1);
$('other').onchange=compare;$('compare').onchange=fit;$('cut').oninput=compare;
$('reset').onclick=screenBox.ondblclick=fit;
$('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():$('stage').requestFullscreen();
document.addEventListener('keydown',e=>{
  if(e.target.matches('input,textarea,select')||e.altKey||e.ctrlKey)return;
  if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();step(e.key==='ArrowRight'?1:-1);}
});
screenBox.onwheel=e=>{
  if($('compare').selectedIndex)return;
  e.preventDefault();zoom=Math.max(1,Math.min(6,zoom*Math.exp(-e.deltaY*.002)));
  if(zoom===1)dx=dy=0;
  transform();
};
screenBox.onpointerdown=e=>{
  if(!current||$('compare').selectedIndex||e.button)return;
  screenBox.setPointerCapture(e.pointerId);
  drag={x:e.clientX,y:e.clientY,dx,dy};
};
screenBox.onpointermove=e=>{
  if(!drag||zoom===1)return;
  dx=drag.dx+e.clientX-drag.x;dy=drag.dy+e.clientY-drag.y;transform();
};
screenBox.onpointercancel=()=>drag=null;
screenBox.onpointerup=e=>{
  if(!drag)return;
  const delta=e.clientX-drag.x;drag=null;
  if(zoom===1&&Math.abs(delta)>35)step(delta<0?1:-1);
};
projects.forEach((p,i)=>option('cast',p.character,i));

