// Local decision helper, not an installer or a content classifier.
// Input describes already-understood task and actual installed dependencies.
'use strict';
const choices = {
  'simple-ui': ['native-css','motion-core'],
  'live-ui': ['motion','anime','native-css','motion-core'],
  'svg-motion': ['anime','motion','native-css','motion-core','two'],
  'product-video': ['hyperframes','remotion','motion-canvas','motion-core'],
  'explainer': ['motion-canvas','remotion','hyperframes','motion-core'],
  'math': ['manim','motion-canvas','motion-core'],
  'editor': ['konva','native-svg'],
  'vector-playback': ['lottie'],
  'agent-ui': ['affectui','motion','native-css'],
  'vector-canvas': ['two','native-svg','anime'],
  '3d-web': ['lume','three'],
  'gif': ['gifenc','encoder'],
  'numeric': ['motion-core','native-css','ola','shifty','tweenjs']
};
const existingPriority = new Set(['motion-core','native-css','native-svg','hyperframes','three','encoder']);
const legacy = new Set(['tweenjs','shifty','ola']);
function route(input={}) {
  if (!input || typeof input !== 'object' || Array.isArray(input)) throw Error('Expected structured task');
  const {task, stack='', installed=[], requested=null, available=null, exactEdit=false, complex=false} = input;
  if (!Array.isArray(installed) || installed.some(x=>typeof x!=='string') ||
      (available!==null && (!Array.isArray(available)||available.some(x=>typeof x!=='string')))) throw Error('Expected engine string arrays');
  if (exactEdit || ['static','script-only','audit-only','export-only'].includes(task))
    return {primary:null,action:'preserve',reason:'No new engine; preserve current output/workflow'};
  if (!Object.hasOwn(choices,task)) throw Error('Unrecognized motion task');
  let candidates=[...choices[task]];
  if (task==='live-ui' && stack==='vanilla') candidates=['anime','native-css','motion-core','motion'];
  if (task==='live-ui' && !complex && stack!=='react' && !installed.some(x=>candidates.includes(x))) candidates=['native-css','motion-core','anime','motion'];
  if (task==='product-video' && stack==='react') candidates=['remotion','hyperframes','motion-canvas','motion-core'];
  if (task==='editor' && !complex) candidates=['native-svg','konva'];
  if (requested && !candidates.includes(requested)) return {primary:null,action:'review',reason:'Requested tool does not fit this task; reconcile before adding'};
  const usable=candidates.filter(x=>available===null||available.includes(x)||installed.includes(x));
  if (requested&&!usable.includes(requested)) return {primary:null,action:'review',reason:'Requested engine unavailable; use suitable existing workflow or discuss limitation'};
  const current=usable.find(x=>installed.includes(x));
  const primary=requested || current || usable.find(x=>!legacy.has(x)) || usable[0] || null;
  if (!primary) return {primary:null,action:'review',reason:'No compatible available engine; do not promise unsupported output'};
  return {primary,action:installed.includes(primary)?'reuse':existingPriority.has(primary)?'use-existing-or-native':'check-docs-license-and-dependencies',
    alternatives:usable.filter(x=>x!==primary),
    reason:requested?'Explicit compatible choice':current?'Reuse installed compatible engine':'Choose by task and output'};
}
module.exports={route,choices};
if(require.main===module){
 try { const raw=process.argv[2]; if(!raw) throw Error('Provide JSON task as argv[2]'); console.log(JSON.stringify(route(JSON.parse(raw)),null,2)); }
 catch(e){ console.error(e.message); process.exitCode=2; }
}
