// Run the embedded script against synthetic DOM geometry without network access.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(process.argv[2],'utf8');
const nodes={},cache=new Map();
class Element{
  constructor(tag){
    this.tag=tag;this.style={};this.dataset={};this.events={};this.children=[];
    this.classList={toggle:(name,v)=>this[name]=v};this.value='0';this.selectedIndex=0;
    this.naturalWidth=400;this.naturalHeight=400;
  }
  set textContent(s){this.children=[];this.content=s;}
  set id(id){nodes[id]=this}
  add(o){this.append(o)}
  append(el){this.children.push(el)}
  prepend(el){this.children.unshift(el)}
  replaceChildren(){this.children=[]}
  querySelector(tag){return this.children.find(x=>x.tag===tag)}
  getBoundingClientRect(){return {left:0,top:0,width:800,height:400}}
  addEventListener(name,f){this.events[name]=f}
  removeAttribute(k){delete this[k]}
  setPointerCapture(){}
  click(){if(this.onclick)this.onclick()}
}
for(const [,id] of html.matchAll(/ id="(\w+)"/g))nodes[id]=new Element(id);
const document={getElementById:id=>nodes[id],createElement:t=>new Element(t),
  addEventListener(){},querySelectorAll:()=>[]};
let saved;
const env={document,Image:Element,Option:Element,ResizeObserver:class{observe(){}},
  location:{pathname:'/test'},localStorage:{getItem:k=>cache.get(k),setItem:(k,v)=>cache.set(k,v)},
  crypto:require('node:crypto'),Blob,URL:{createObjectURL:b=>{saved=b;return 'test'}},setTimeout(){},assert};
const code=html.split('<script>')[1].split('</script>')[0];
vm.runInNewContext(code+ `
for(let i=0;i<8;i++){assert.equal(current.angle,i*45);$('next').click()}
assert.equal(current.angle,0);$('prev').click();assert.equal(current.angle,315);$('next').click();
$('compare').selectedIndex=2;fit();assert.equal($('cut').hidden,false);
$('compare').selectedIndex=1;fit();assert.equal(screenBox.pair,true);
function press(name){$('review').children.find(b=>b.content===name).click()}
function mark(x,y,u,v){
  screenBox.events.pointerdown({clientX:x,clientY:y,stopImmediatePropagation(){}});
  screenBox.events.pointerup({clientX:u,clientY:v});
}
press('revise');press('point');mark(50,10,50,10);mark(400,200,400,200);
press('rect');mark(500,300,300,100);
const entry=feedback().get(key(current));
assert.equal(entry.marks.length,2);assert.equal(entry.marks[0].x,.5);
assert.equal(entry.marks[1].x,.25);assert.equal(entry.marks[1].y,.25);
exportReview();
`,env);
saved.text().then(s=>fs.writeFileSync(process.argv[3],s));
