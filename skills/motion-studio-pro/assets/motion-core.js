/* Motion Studio Pro: independent implementation; no external dependencies. */
(function(root,factory){
  const api=factory();
  if(typeof module==='object'&&module.exports) module.exports=api;
  else root.MotionStudio=api;
})(typeof globalThis!=='undefined'?globalThis:this,function(){
  'use strict';
  const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
  const mix=(a,b,p)=>a+(b-a)*p;
  const ease={
    linear:p=>clamp(p),
    smooth:p=>{p=clamp(p);return p*p*(3-2*p);},
    quint:p=>{p=clamp(p);return p*p*p*(p*(p*6-15)+10);},
    out:p=>1-Math.pow(1-clamp(p),3),
    in:p=>Math.pow(clamp(p),3)
  };
  const presets=Object.freeze({
    track:{k:960,zeta:1}, release:{k:280,zeta:.68},
    panel:{k:240,zeta:.92}, front:{k:600,zeta:.92},
    tail:{k:170,zeta:.75}, snap:{k:500,zeta:.60}, fade:{k:400,zeta:1}
  });
  function stateAt(x0,v0,target,dt,k=280,zeta=.68){
    if(![x0,v0,target,dt,k,zeta].every(Number.isFinite)||k<=0||zeta<=0||dt<0) throw Error('Invalid spring state');
    if(dt===0) return {x:x0,v:v0};
    const w=Math.sqrt(k), a=w*zeta, y=x0-target;
    let displacement, velocity;
    if(Math.abs(zeta-1)<1e-6){
      const b=v0+w*y,e=Math.exp(-w*dt);
      displacement=e*(y+b*dt); velocity=e*(b-w*(y+b*dt));
    }else if(zeta<1){
      const wd=w*Math.sqrt(1-zeta*zeta), b=(v0+a*y)/wd;
      const C=Math.cos(wd*dt),S=Math.sin(wd*dt),e=Math.exp(-a*dt);
      displacement=e*(y*C+b*S);
      velocity=e*(-a*(y*C+b*S)+wd*(-y*S+b*C));
    }else{
      const b=w*Math.sqrt(zeta*zeta-1);
      const r1=-k/(a+b),r2=-a-b;
      const c1=(v0-r2*y)/(r1-r2),c2=y-c1;
      const e1=Math.exp(r1*dt),e2=Math.exp(r2*dt);
      displacement=c1*e1+c2*e2;velocity=r1*c1*e1+r2*c2*e2;
    }
    return {x:target+displacement,v:velocity};
  }
  function createSpring(initial=0,preset='release',reduced=false){
    const opt=typeof preset==='string'?presets[preset]:preset;
    if(!opt) throw Error('Unknown spring preset');
    let x=initial,v=0,target=initial,instant=!!reduced;
    return {
      set(to){if(!Number.isFinite(to))throw Error('Invalid target');target=to;if(instant){x=target;v=0;}return this;},
      step(dt){if(instant){x=target;v=0;}else({x,v}=stateAt(x,v,target,dt,opt.k,opt.zeta));return x;},
      settled(positionEps=.01,velocityEps=.01){return Math.abs(x-target)<=positionEps&&Math.abs(v)<=velocityEps;},
      snap(){x=target;v=0;return x;},
      reduce(value){instant=!!value;if(instant)this.snap();return this;},
      get value(){return x;}, get velocity(){return v;}, get target(){return target;}
    };
  }
  // An absolute-time, damped response blended into its final value; endpoint
  // exactly 1, smooth landing rather than a truncated oscillation.
  function damped(p,{frequency=12,zeta=.66,finish=.78}={}){
    p=clamp(p);
    if(p===0||p===1)return p;
    const y=stateAt(0,0,1,p,frequency*frequency,zeta).x;
    return mix(y,1,ease.quint((p-finish)/(1-finish)));
  }
  function segment(t,a,b,curve=ease.smooth){
    if(!(b>a))throw Error('segment end must be greater than start');
    return curve(clamp((t-a)/(b-a)));
  }
  function timeline(t,frames,curve=ease.smooth){
    if(!frames.length)throw Error('No keyframes');
    if(t<=frames[0][0])return frames[0][1];
    for(let i=1;i<frames.length;i++){
      const [a,x]=frames[i-1],[b,y]=frames[i];
      if(b<=a)throw Error('Keyframes must be sorted with distinct times');
      if(t<=b)return mix(x,y,segment(t,a,b,frames[i][2]||curve));
    }
    return frames[frames.length-1][1];
  }
  function register(scene){
    if(typeof window==='undefined')throw Error('Browser required');
    const {duration,fps,width,height,draw}=scene;
    if(![duration,fps,width,height].every(x=>Number.isFinite(x)&&x>0)||typeof draw!=='function')throw Error('Invalid scene');
    let raf=0,preview=false;
    const stop=()=>{preview=false;cancelAnimationFrame(raf);};
    const api={duration,fps,width,height,renderAt(t,canvas){
      if(!Number.isFinite(t))throw Error('Invalid time');
      stop();return draw(clamp(t,0,duration),canvas)===true;
    }};
    window.d3Motion=api;
    return {api,stop,play({loop=true}={}){
      stop();preview=true;const start=performance.now();
      const tick=now=>{
        if(!preview||window.__D3_EXPORTING__){stop();return;}
        const elapsed=(now-start)/1000,t=loop?elapsed%duration:Math.min(elapsed,duration);
        draw(t); if(!loop&&elapsed>=duration){stop();return;}raf=requestAnimationFrame(tick);
      };raf=requestAnimationFrame(tick);
    }};
  }
  return {clamp,mix,ease,presets,stateAt,createSpring,damped,segment,timeline,register};
});
