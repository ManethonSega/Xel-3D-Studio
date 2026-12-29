// The solver supplies the closed branch at each half degree. Compose child
// transforms in the same parent order as the collision tests.
export function coupledPose(result, values, M, V) {
  const relative = new Map(), world = new Map();
  const move = v => M().makeTranslation(...v);
  const rotate = (axis,p,a) => move(p)
    .multiply(M().makeRotationAxis(V(...axis),a*Math.PI/180))
    .multiply(move(p.map(x=>-x)));
  result.controls.forEach(({type,parts,axis,pivot,pivots,frames,usable},i)=>{
    const value = values[i];
    if (type==='fourbar') {
      const [link,out,...delta] = frames[Math.round((value-usable[0])*2)];
      relative.set(parts[1], rotate(axis,pivots[0],value));
      relative.set(parts[2], move(delta).multiply(rotate(axis,pivots[1],link)));
      relative.set(parts[3], rotate(axis,pivots[2],out));
    } else relative.set(parts[1], type==='slide'
      ? move(axis.map(n=>n*value)) : rotate(axis,pivot,value));
  });
  for (const k of result.order) {
    const parent=world.get(result.parents[k]);
    world.set(k,(parent ? parent.clone() : M()).multiply(relative.get(k)||M()));
  }
  return world;
}

export function coupledPanel(e,values,{sub,btn,range,pair,esc,items}) {
  const sliders = spin => e.controls.map((s,i)=>{
    if ((s.type==='spin')!==spin) return '';
    const [min,max]=s.usable||s.range;
    const unit=s.type==='slide'?' mm':'°';
    return '<div style="margin:12px 0">'+
      '<div class="readout"><label for="pose-'+i+'">'+esc(s.label)+'</label><b><output id="poseValue'+i+'">'+values[i]+unit+'</output></b></div>'+
      range('pose-'+i,values[i],max,spin?'any':0.5,min,s.label)+'</div>';
  }).join('');
  const stops=Object.entries(e.limits).map(([k,[v,parts]])=>{
    const ctrl=e.controls[Number(k.slice(0,-1))];
    return ctrl.label+' at '+v+(ctrl.type==='slide'?' mm':'°')+' · '+parts.join(' / ');
  });
  const spins=sliders(true);
  return sub('Coupled motion','<p>Move several controls together. Ranges include the specified stop margins.</p>'+
    sliders(false)+btn('poseReset','','Reset position','wide'))+
    (spins?sub('Independent rotation',spins):'')+
    sub('Motion checks',pair('Combined poses',e.coupledPoses)+pair('Independent rotations',e.independentRoll)+
    pair('Travel combinations',e.assemblyExtremes)+pair('Moving pair tests',e.pairSamples)+
    (e.controls.some(s=>s.frames)?pair('Loop error',e.maxLoopError.toExponential(2)+' mm'):'')+
    '<p>Sampled positions only. Check fit on a printed prototype.</p>')+
    (stops.length?sub('First contact or travel limit',items(stops)):'');
}
