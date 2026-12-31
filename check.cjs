const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');
const html = fs.readFileSync('docs/index.html','utf8');
assert.equal(html,fs.readFileSync('index.html','utf8'));
const counters = [...html.matchAll(/<script type="text\/javascript">([\s\S]*?)<\/script>/g)];
assert.equal(counters.length,1);
assert.equal(html.split('https://mc.yandex.ru/watch/116597101').length,2);
const analytics = {
 location:{protocol:'https:',href:'https://example.org/#library'},
 document:{scripts:[],referrer:'',createElement:()=>({}),
  getElementsByTagName:()=>[{parentNode:{insertBefore:s=>analytics.document.scripts.push(s)}}]}
};
analytics.window=analytics;
vm.runInNewContext(counters[0][1],analytics);
assert.equal(analytics.document.scripts.length,1);
assert.equal(analytics.document.scripts[0].src,'https://mc.yandex.ru/metrika/tag.js?id=116597101');
assert.equal(analytics.document.scripts[0].async,1);
assert.equal(analytics.ym.a.length,1);
const [counterId,command,options]=analytics.ym.a[0];
assert.equal(counterId,116597101);
assert.equal(command,'init');
assert.deepEqual({...options},{ssr:true,webvisor:true,clickmap:true,ecommerce:'dataLayer',
 referrer:'',url:analytics.location.href,accurateTrackBounce:true,trackLinks:true,trackHash:true});
vm.runInNewContext(counters[0][1],{location:{protocol:'file:'}});
const script = html.split('<script>')[1].split('</script>')[0];
let clipboard;
const storage=new Map(), listeners={};
const nodes = new Map();
function node(k) {
 if(!nodes.has(k)) nodes.set(k,{innerHTML:'',value:'',className:'',querySelector:node,
   querySelectorAll:q=>q==='.option'?[node(0),node(1),node(2)]:[node('input'),node('select')],
   addEventListener(name,fn){listeners[name]=fn},setAttribute(k,v){this[k]=v},removeAttribute(k){delete this[k]},focus(){},scrollIntoView(){}});
 return nodes.get(k);
}
const ctx = {window:{},document:{querySelector:node,getElementById:node},
 location:{hash:''},scrollTo(){},navigator:{clipboard:{writeText:s=>clipboard=s}},
 localStorage:{getItem:key=>storage.get(key),setItem:(key,v)=>storage.set(key,v)}};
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
assert.equal(JSON.parse(storage.get('ai-roadmap-v2')).length,20);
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
assert.equal(new Set(imgs).size,19);
assert.equal(imgs.length,19);
assert.equal(run('Object.keys(videos).length'),19);
assert.equal(node('results').innerHTML.match(/После просмотра/g).length,19);
assert(node('results').innerHTML.includes('cuGlmlyViYk&amp;t=683s'));
const button={dataset:{video:'cuGlmlyViYk'},setAttribute(k,v){this[k]=v}};
const click=()=>listeners.click({target:{closest:()=>button}});
click();
assert.deepEqual(JSON.parse(storage.get('ai-roadmap-watched-v1')),['cuGlmlyViYk']);
assert.equal(JSON.parse(storage.get('ai-roadmap-v2')).length,20);
node('input').value='Playwright';node('input').oninput();
assert(node('results').innerHTML.includes('Playwright MCP'));
node('viewed').value='seen';node('select').value='aqa';
node('level').value='Средний';node('level').onchange();
assert.equal(node('results').innerHTML.match(/class="media"/g).length,1);
node('select').value='ops';node('select').onchange();
assert(node('results').innerHTML.includes('Ничего не нашлось'));
node('resetFilters').onclick();
click();
assert.equal(storage.get('ai-roadmap-watched-v1'),'[]');
console.log('OK: 6 routes, 20 exercises, QA demo, library, 19 videos, filters and viewing history');

// Snapshot of the public routes before the library update (0d73654).
const previous = {
 dev:['trace','regression','patch','review'], qa:['matrix','isolate','report'],
 aqa:['oracle','contract','mutation','flake'], analyst:['questions','state','accept'],
 ops:['incident','hypotheses','runbook'], lead:['pilot','challenge','decision']
};
storage.clear();
storage.set('ai-roadmap-v2', JSON.stringify(['dev/trace','qa/matrix']));
function reload(hash) {
 nodes.clear();
 const page=vm.createContext({...ctx,window:{},location:{hash},document:{...ctx.document}});
 vm.runInContext(script,page);
 return expr=>vm.runInContext(expr,page);
}
const upgraded=reload('#dev/regression');
assert.equal(upgraded("count('dev')"),1);
assert.equal(upgraded("target('dev')"),'dev/regression');
assert.equal(upgraded('watched.size'),0);
node(0).onclick();
node('finish').onclick({currentTarget:node('finish')});
click();
const restored=reload('#lab');
assert(restored("done.has('dev/trace') && done.has('dev/regression') && done.has('qa/matrix')"));
assert.equal(restored('done.size'),3);
assert(restored("watched.has('cuGlmlyViYk')"));
assert(node('main').innerHTML.includes('<h2>'+restored('roles.dev.steps[0].title')+'</h2>'));
for(const [id,keys] of Object.entries(previous)){
 for(const key of keys){
  const step=restored('roles')[id].steps.find(s=>s.key===key);
  assert(step, id+'/'+key);
  restored("location.hash='#"+id+"/"+key+"';draw()");
  assert(node('main').innerHTML.includes('<h2>'+step.title+'</h2>'));
 }
}
console.log('OK: upgrade, old and new marks, viewing history and original routes');
