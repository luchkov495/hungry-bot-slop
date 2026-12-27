window.MotionKit=(()=>{
 const active=new WeakMap();
 function phase(t,start,duration){return duration<=0?Number(t>=start):Math.min(1,Math.max(0,(t-start)/duration))}
 function move(el,target,ms=240){
 const from=Object.fromEntries(Object.keys(target).map(k=>[k,getComputedStyle(el)[k]]));
 active.get(el)?.cancel();Object.assign(el.style,target);
 if(matchMedia('(prefers-reduced-motion: reduce)').matches||ms<=0||!el.animate)return Promise.resolve(true);
 const a=el.animate([from,target],{duration:ms,easing:'cubic-bezier(.22,.75,.22,1)'});
 active.set(el,a);return a.finished.then(()=>true,()=>false).finally(()=>{if(active.get(el)===a)active.delete(el)});
 }
 function reveal(el,ms=460){el.style.clipPath='inset(100% 0 0 0)';return move(el,{clipPath:'inset(0% 0 0 0)'},ms)}
 return {move,reveal,phase};
})();