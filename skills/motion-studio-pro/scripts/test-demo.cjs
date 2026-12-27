// Verify standalone script/state logic even on hosts without a browser.
// This is not a pixel or end-to-end browser test.
const fs=require('node:fs'),path=require('node:path'),vm=require('node:vm'),assert=require('node:assert/strict');
class Node {
  constructor(){this.style={};this.children=[];this.events={};this.classes=new Set();this.classList={add:x=>this.classes.add(x),remove:x=>this.classes.delete(x)};this.textContent='';}
  append(x){this.children.push(x);}
  addEventListener(k,f){this.events[k]=f;}
}
const nodes=Object.fromEntries(['stage','metric','comparison','chart','action','cursor','before','after','mode'].map(k=>[k,new Node()]));
const body=new Node(), media={matches:false,addEventListener(){}};
let clock=0,raf=0;
const ctx={document:{body,querySelector:s=>nodes[s.slice(1)],createElement:()=>new Node()},performance:{now:()=>clock},requestAnimationFrame:()=>++raf,cancelAnimationFrame:()=>{},matchMedia:()=>media,innerWidth:960,innerHeight:540,addEventListener(){},console};
ctx.window=ctx;ctx.globalThis=ctx;vm.createContext(ctx);
const root=path.resolve(__dirname,'..');
let html=fs.readFileSync(path.join(root,'assets/demo-template.html'),'utf8').replace('/*__MOTION_CORE__*/',fs.readFileSync(path.join(root,'assets/motion-core.js'),'utf8'));
for(const [,source] of html.matchAll(/<script>([\s\S]*?)<\/script>/g))vm.runInContext(source,ctx);
assert.equal(ctx.d3Motion.width,960);assert.equal(ctx.d3Motion.fps,60);
ctx.__D3_EXPORTING__=true;
function read(t){ctx.d3Motion.renderAt(t);return JSON.stringify(Object.values(nodes).map(n=>[n.textContent,n.style,n.children.map(b=>b.style)]));}
const a=read(3.25);read(0);assert.equal(nodes.metric.textContent,'1,250');read(6);assert.equal(nodes.metric.textContent,'1,625');assert.equal(read(3.25),a);
assert.ok(!a.includes('NaN'));assert.equal(nodes.chart.children.length,7);
console.log('PASS: independent seek state, numeric labels and render contract');
