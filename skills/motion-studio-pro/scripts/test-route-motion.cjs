'use strict';
const assert=require('node:assert/strict');
const {route,choices}=require('./route-motion.cjs');
const cases=[
 [{task:'static'},null,'preserve'],[{task:'live-ui',exactEdit:true},null,'preserve'],
 [{task:'script-only'},null,'preserve'],[{task:'export-only'},null,'preserve'],
 [{task:'simple-ui'},'native-css'],[{task:'live-ui',stack:'react',complex:true},'motion'],
 [{task:'live-ui',stack:'vanilla',complex:true},'anime'],
 [{task:'svg-motion'},'anime'],[{task:'live-ui',installed:['anime']},'anime','reuse'],
 [{task:'product-video',stack:'react'},'remotion'],[{task:'product-video'},'hyperframes'],
 [{task:'product-video',stack:'react',installed:['hyperframes']},'hyperframes','reuse'],
 [{task:'explainer'},'motion-canvas'],[{task:'math'},'manim'],
 [{task:'math',available:['motion-canvas']},'motion-canvas'],
 [{task:'editor'},'native-svg'],[{task:'editor',complex:true},'konva'],
 [{task:'editor',complex:true,installed:['native-svg']},'native-svg','reuse'],
 [{task:'vector-playback'},'lottie'],[{task:'agent-ui'},'affectui'],
 [{task:'vector-canvas'},'two'],[{task:'3d-web'},'lume'],
 [{task:'3d-web',installed:['three']},'three','reuse'],[{task:'gif'},'gifenc'],
 [{task:'numeric'},'motion-core'],[{task:'numeric',installed:['ola']},'ola','reuse'],
 [{task:'numeric',requested:'shifty'},'shifty'],[{task:'numeric',requested:'tweenjs'},'tweenjs'],
 [{task:'numeric',requested:'ola'},'ola'],[{task:'product-video',requested:'konva'},null,'review'],
 [{task:'vector-playback',available:[]},null,'review'],
 [{task:'live-ui',requested:'motion',available:['native-css']},null,'review']
];
for(const [input,primary,action] of cases){
 const result=route(input);assert.equal(result.primary,primary,JSON.stringify(input));
 if(action)assert.equal(result.action,action,JSON.stringify(input));
}
assert.throws(()=>route({task:'bogus'}));
assert.throws(()=>route({task:'numeric',installed:'ola'}));
assert.throws(()=>route({task:'editor',available:[2]}));
assert.equal(new Set(Object.values(choices).flat()).size,20);
console.log('Motion routing: '+(cases.length+4)+' checks passed');
