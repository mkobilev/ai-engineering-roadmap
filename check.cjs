const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');
const html = fs.readFileSync('docs/index.html','utf8');
assert.equal(html,fs.readFileSync('index.html','utf8'));
const script = html.split('<script>')[1].split('</script>')[0];
let saved, clipboard;
const nodes = new Map();
function node(k) {
 if(!nodes.has(k)) nodes.set(k,{innerHTML:'',value:'',className:'',querySelector:node,
   querySelectorAll:q=>q==='.option'?[node(0),node(1),node(2)]:[node('input'),node('select')],
   addEventListener(){},setAttribute(k,v){this[k]=v},removeAttribute(k){delete this[k]},focus(){},scrollIntoView(){}});
 return nodes.get(k);
}
const ctx = {window:{},document:{querySelector:node,getElementById:node},
 location:{hash:''},scrollTo(){},navigator:{clipboard:{writeText:s=>clipboard=s}},
 localStorage:{getItem:()=>saved,setItem:(key,v)=>saved=v}};
vm.createContext(ctx);
vm.runInContext(script,ctx);
const run=s=>vm.runInContext(s,ctx);
assert.equal(node('main').innerHTML.match(/class="card"/g).length,6);
const starts=new Set();
for (const [id,r] of Object.entries(run('roles'))){
 starts.add(r.steps[0].title);
 assert.equal(run("count('"+id+"')"),0);
 for(const s of r.steps){
  ctx.location.hash='#'+id+'/'+s.key; run('draw()');
  assert(node('main').innerHTML.includes(s.title));
  node('copy').onclick({currentTarget:node('copy')});
  for(const part of [s.prompt,s.extra,r.data])assert(clipboard.includes(part));
  node(s.right).onclick();
  assert(node('feedback').innerHTML.includes('Верно.'));
  node('finish').onclick({currentTarget:node('finish')});
 }
 assert.equal(run("count('"+id+"')"),r.steps.length);
}
ctx.location.hash='#routes'; run('draw()');
assert.equal(node('nav-paths')['aria-current'],'page');
assert.equal(node('main').innerHTML.match(/Пройдено /g).length,6);
assert.equal(starts.size,6);
assert.equal(JSON.parse(saved).length,20);
node('#restart').onclick();
node('input').value='кофе'; node('input').oninput(); node('#clear').onclick();
assert.equal(node('input').value,'');
assert(!node('[aria-live]').innerHTML.includes('A17'));
assert(node('[aria-live]').innerHTML.includes('A18'));
for(const hash of ['#library','#home','#start','#lab','#dev/review','#qa/matrix','#library/lead']){
 ctx.location.hash=hash; run('draw()');
}
node('select').value='';node('input').value='';node('input').oninput();
const imgs=node('results').innerHTML.match(/https:\/\/i.ytimg.com\/vi\/[\w-]{11}\/mqdefault.jpg/g);
assert.equal(new Set(imgs).size,7);
node('input').value='Playwright';node('input').oninput();
assert(node('results').innerHTML.includes('Playwright MCP'));
console.log('OK: 6 routes, 20 exercises, QA demo, library, 7 covers');
