const fs = require('node:fs'), vm = require('node:vm'), assert = require('node:assert/strict');
const script = fs.readFileSync('docs/index.html','utf8').split('<script>')[1].split('</script>')[0];
let saved;
const el = {scrollIntoView(){},querySelector(){return this},value:''};
const ctx = {window:{},document:{querySelector:()=>el,getElementById:()=>el},
 location:{hash:'#dev'},localStorage:{getItem:()=>saved,setItem:(key,v)=>saved=v}};
vm.createContext(ctx);
vm.runInContext(script,ctx);
for (const role of ['dev','qa','aqa','analyst','ops','lead']){
 ctx.location.hash='#'+role;
 vm.runInContext('draw()',ctx);
 assert.equal(el.innerHTML.match(/<details/g).length,5);
}
(async()=>{
 await el.onclick({target:{classList:{contains:()=>false},dataset:{key:'scope'}}});
 assert.equal(saved,'["scope"]');
 ctx.location.hash='#dev/review';
 vm.runInContext('draw()',ctx);
 assert.match(el.innerHTML,/u-review" open/);
 assert.match(el.innerHTML,/1 \/ 5/);
 ctx.location.hash='#lab';
 vm.runInContext('draw()',ctx);
 assert.match(el.innerHTML,/def export/);
 ctx.location.hash='#library';
 vm.runInContext('draw()',ctx);
 el.value='Playwright'; el.oninput();
 assert.match(el.innerHTML,/Playwright MCP/);
 console.log('OK');
})();
