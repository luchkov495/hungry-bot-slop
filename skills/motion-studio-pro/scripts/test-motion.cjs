const assert=require('node:assert/strict');
const m=require('../assets/motion-core.js');
const near=(a,b,t=1e-8)=>assert.ok(Math.abs(a-b)<t,`${a} != ${b}`);
for(const zeta of [.6,1,1.4]){
  let a=m.stateAt(3,-2,88,.6,280,zeta),b=m.stateAt(3,-2,88,.15,280,zeta);
  b=m.stateAt(b.x,b.v,88,.45,280,zeta);
  near(a.x,b.x);near(a.v,b.v);
}
for(const preset of Object.keys(m.presets)){
  for(const fps of [30,60,120]){
    const sp=m.createSpring(0,preset).set(100);
    for(let i=0;i<fps*3;i++)sp.step(1/fps);
    near(sp.value,100,.001);assert.ok(sp.settled());
  }
}
const sp=m.createSpring(0).set(40);sp.step(.05);const x=sp.value,v=sp.velocity;sp.set(-40);near(x,sp.value);near(v,sp.velocity);sp.reduce(true);assert.equal(sp.value,-40);
assert.equal(m.damped(0),0);assert.equal(m.damped(1),1);
for(let i=0;i<=120;i++)assert.ok(Number.isFinite(m.damped(i/120)));
near(m.timeline(.5,[[0,10],[1,30]],m.ease.linear),20);
near(m.timeline(-1,[[0,10],[1,30]]),10);near(m.timeline(2,[[0,10],[1,30]]),30);
assert.throws(()=>m.stateAt(0,0,1,-1));
console.log('PASS: spring semigroup, convergence at 30/60/120 Hz, retarget, motion reduction, easing and timeline');
