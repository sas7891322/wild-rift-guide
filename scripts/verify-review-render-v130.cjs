const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const read=p=>JSON.parse(fs.readFileSync('assets/data/'+p,'utf8'));
const context=vm.createContext({window:{}});
vm.runInContext(fs.readFileSync('assets/js/review130.js','utf8'),context);
const heroes=read('heroes.json').heroes.concat(read('hwei-profile.json'));
const aram=read('aram/heroes.json').heroes;
const records=heroes.concat(aram,aram.map(h=>({...h.aaaAram,id:h.id+'-aaa'})));
let fields=0;
for(const h of records){
 const r=h.patch73gReview;
 assert.equal(r.patch,'7.3g',h.id);assert(r.fields.length>=11,h.id);
 const html=context.window.WRGReview130.render(r,h.patch73gNumbers,'');
 assert(html.includes('7.3g 逐項複核'),h.id);
 assert(!html.includes('undefined'),h.id);
 for(const f of r.fields){assert(html.includes(f.label),h.id+':'+f.key);assert(f.reason?.length>5,h.id+':'+f.key);fields++;}
}
assert.equal(records.length,490);
assert(!context.window.WRGReview130.render({fields:[],scope:'<script>bad</script>'}).includes('<script>'));
const result={status:'PASS',records:records.length,fields,scope:'All actual 7.3g review objects run through production JavaScript renderer; includes escaping and missing-field checks.'};
fs.writeFileSync('reports/review-render-v130.json',JSON.stringify(result,null,2));console.log(JSON.stringify(result));
