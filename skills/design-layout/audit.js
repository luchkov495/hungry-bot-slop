function gridAudit(root=document,tol=1){
 const issues=[],groups=new Map(),width=document.documentElement.clientWidth;
 if(document.documentElement.scrollWidth>width+tol) issues.push('horizontal scroll');
 for(const el of root.querySelectorAll('[data-left],[data-right],[data-zone]')){
 const r=el.getBoundingClientRect(),id=el.id||el.tagName+' '+el.textContent.trim().slice(0,24);
 if(!r.width||!r.height||getComputedStyle(el).visibility==='hidden')continue;
 if(r.left< -tol||r.right>width+tol||el.scrollWidth>el.clientWidth+tol||el.scrollHeight>el.clientHeight+tol)issues.push([id,'overflow']);
 for(const k of ['left','right','zone']){
 if(!el.dataset[k])continue;
 const key=k+':'+el.dataset[k],prev=groups.get(key)||[];
 for(const [name,b] of prev){
 const delta=k==='zone'?Math.min(Math.min(b.right,r.right)-Math.max(b.left,r.left),Math.min(b.bottom,r.bottom)-Math.max(b.top,r.top)):Math.abs(b[k]-r[k]);
 if(delta>tol)issues.push([key,name,id,delta]);
 }
 prev.push([id,r]);groups.set(key,prev);
 }}
 return issues;
}