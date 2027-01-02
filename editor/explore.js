import { inventionPreview } from './invention.js';
import { check, encode, read, upload } from './geometry.js';
import { packageDownload } from './assembly.js';
import layout from './explore.html';

export function exploration(open, guard) {
  document.body.insertAdjacentHTML('beforeend',layout);
  const el = key => document.getElementById('idea'+key);
  const panel = el('Dialog');
  const message = text => {el('Status').textContent=text;};
  let study,job,offset=0;
  el('Visual').onchange=()=>{
    el('Reference').hidden=el('Visual').value!=='reference';
    el('Locks').hidden=!el('Visual').value;
    el('Count').disabled=el('Priority').disabled=!!el('Visual').value;
  };
  el('Cancel').onclick=async()=>{
    if(!job)return;
    try{await call('assembly',{action:'cancel',job});message('Stopping after the current check…');}
    catch(e){message(e.message);}
  };
  const placeholder=el('Brief').placeholder;
  function method(){
    const invent=el('Method').value==='invent';
    el('Help').hidden=el('Examples').hidden=invent;
    el('Controls').hidden=el('Goal').hidden=el('Targets').hidden=!invent;
    el('Label').textContent=invent?'Functional goal':'Fit requirements in mm';
    el('Brief').placeholder=invent?'Deflect a tab 3 mm under 2 N':placeholder;
    el('Run').textContent=invent?'Invent and save':'Generate three concepts';
  }
  el('Method').onchange=()=>{method();el('Result').hidden=true;message('');};
  el('Pick').onchange=async()=>{
    inventionPreview(el,study);
    if(!study.comparison)return;
    cards();
    try{await invoke({action:'select',...choice()});}
    catch(e){message(e.message);}
  };
  el('Start').onclick=()=>panel.showModal();
  el('Close').onclick=()=>panel.close();
  function choice() {
    return {proposal:study.proposal,image:study.concept,pick:Number(el('Pick').value)};
  }
  async function invoke(args) {
    let reply=(await call('assembly',args)).structuredContent;
    while(reply.ready===false) {
      if(['invent','promote'].includes(args.action)){job=reply.job;el('Cancel').hidden=false;}
      reply=(await call('assembly',{action:'status',job:reply.job})).structuredContent;
    }
    check(reply.passed!==false,reply.reason || 'Could not verify the study.');
    return reply;
  }
  function bind(key,fn) {
    el(key).onclick=async()=>{
      el('Inputs').disabled=true;
      try {await fn();}
      catch(error){message(error.message);}
      finally {job=null;el("Cancel").hidden=true;el('Inputs').disabled=false;}
    };
  }
  const source=()=>({proposal:study.proposal,image:study.concept,inputHash:study.comparison.inputHash});
  const metric=(k,n)=>({fit:(Math.abs(n)<.00001?'Below 0.001':(100*n).toPrecision(3))+'% goal error',material:(n/1000).toFixed(3)+' m filament',
    time:Math.round(n/60)+' min',deflection:n.toFixed(3)+' mm displacement'})[k];
  function cards(){
    const meta=study.comparison, rank=meta.rankings[el('Rank').value], v=meta.visual;
    el('Cards').replaceChildren(...rank.order.map((i,pos)=>{
      const b=document.createElement('button'),c=study.candidates[i],p=c.proof;
      b.textContent=(v?['Original','Revision'][i]:'Design '+(i+1))+(pos||v?'':' · Best')+'\n'+
        (p.family?p.family+'\n':'')+Object.entries(c.metrics).filter(([k,n])=>n!=null&&!(p.family&&k==='fit')).map(([k,n])=>metric(k,n)).join('\n')+
        (c.sensitivity||[]).map(t=>'\n'+t.minML.toFixed(2)+' to '+t.maxML.toFixed(2)+' mL').join('');
      b.setAttribute('aria-pressed',String(i===choice().pick));
      b.onclick=()=>{el('Pick').value=String(i);el('Pick').onchange();};
      return b;
    }));
    el('Why').textContent=v?('Contour score '+v.initial+' → '+v.proposed+' · '+v.status+'. '+Object.entries(v.edits).map(([k,x])=>k+' +'+x+' mm. ').join('')+'Protected bands '+(v.locked.join(', ')||'none')) :
      (rank.order.length<2?'One verified result.':'Design '+(rank.order[0]+1)+' compared with '+(rank.order[1]+1)+' · '+
      (rank.versusRunnerUp.map(d=>(d.delta>0?'+':'')+metric(d.metric,d.delta)).join(' · ')||'equal measurements'));
    if(study.objective.domain==='arm'){
      const p=study.candidates[choice().pick].proof;
      const pair=values=>values.map(n=>n.toFixed(3)).join(' / ')+' mm';
      el('Why').textContent+=' Vertical / lateral, beam '+pair(p.beamMM)+', '+p.model+' '+pair(p.predictedMM)+'. '+p.method;
    }
  }
  async function browse(at){
    const r=await invoke({action:'catalogue',...source(),offset:at,frontier:el('Frontier').checked,priority:el('Rank').value});
    offset=r.offset;
    el('List').replaceChildren(...r.items.map((row,i)=>new Option((offset+i+1)+' / '+r.total+' · '+row.id.slice(0,8)+' · '+row.state,row.id)));
    el('Prev').disabled=!offset;
    el('Next').disabled=offset+r.items.length>=r.total;
    el('Promote').disabled=!r.items.length;
  }
  el('Browse').ontoggle=()=>{if(el('Browse').open)browse(0).catch(e=>message(e.message));};
  bind('Prev',()=>browse(Math.max(0,offset-24)));
  bind('Next',()=>browse(offset+24));
  bind('Frontier',()=>browse(0));
  bind('Previous',async()=>display(await invoke({action:'recall',proposal:study.parentProposal})));
  bind('Promote',async()=>{
    guard();message('Rebuilding and verifying…');
    await display(await invoke({action:'promote',...source(),candidateId:el('List').value}));
  });
  el('Rank').onchange=cards;
  async function display(next) {
    const data=await read(next.concept);
    el('Photo').src='data:image/png;base64,'+encode(data);
    study=next;
    el('Method').value=study.objective?'invent':'explore';
    method();
    el('Brief').value=study.brief;
    el('Pick').replaceChildren(...study.candidates.map((c,i)=>
      new Option('Concept '+(i+1)+' · '+(c.slicing.filamentMM/1000).toFixed(2)+' m filament',i)));
    el('Pick').value=String(study.selected??study.preferred);
    const meta=study.comparison;
    el('Count').value=meta?String(study.candidates.length):'';
    el('Priority').value=meta?.priority||'balanced';
    el('Fill').value=meta?.source.fill?.join(', ')||'';
    el('Frontier').checked=false;
    el('Visual').value=meta?.visual?(meta.source.visual.axis?'axis':'reference'):'';
    el('Reference').value='';
    el('Visual').onchange();
    for(const box of el('Locks').querySelectorAll('input'))box.checked=!!meta?.visual?.locked.includes(box.value);
    el('Compare').hidden=!meta;
    if(meta){
      el('Browse').open=false;
      el('Browse').hidden=!!meta.visual;
      el('Previous').hidden=!study.parentProposal;
      el('Rank').replaceChildren(...Object.keys(meta.rankings).filter(k=>k!=='fit'||study.objective.domain!=='arm'||meta.priority==='fit').map(k=>new Option(k,k)));
      el('Rank').value=meta.priority;
      el('Profile').textContent=meta.profile+'. Estimates only. The image marks the original recommendation.';
      el('Summary').textContent=meta.total+' screened · '+meta.frontierCount+' trade-offs';
      el('Changes').hidden=!meta.visual?.changes;
      if(meta.visual?.changes)el('Changes').src='data:image/png;base64,'+encode(await read(meta.visual.changes));
      cards();
    }
    el('Back').hidden=!study.revisionOf;
    el('Result').hidden=false;
    el('Note').value='';
    el('Key').value=study.proposal;
    inventionPreview(el,study);
    if(study.objective){
      message('Verified '+study.candidates.length+' design'+(study.candidates.length===1?'':'s')+'. Design '+(study.preferred+1)+' is saved in Projects. Keep the study ID to reopen all exports.');
      return;
    }
    message('Checked STEP, mesh and 0.2 mm slice. Test fit and loads physically.');
  }
  bind('Run',async()=>{
    const brief=el('Brief').value.trim();
    check(brief,'Enter what the product must fit.');
    guard();
    const action=el('Method').value;
    message('Checking local engines…');
    while(!(await call('cad_setup',{})).structuredContent.ready)message('Installing local engines…');
    message('Searching, testing and slicing. This can take several minutes.');
    const args={action,brief};
    if(action==='invent'){
      if(el('Count').value)args.compareCount=Number(el('Count').value);
      if(el('Priority').value!=='balanced')args.priority=el('Priority').value;
      if(el('Fill').value.trim())args.fill=el('Fill').value.trim().split(/[,\s]+/).map(Number);
      if(el('Visual').value){
        args.compareCount=2;args.priority='balanced';
        args.visual={locked:[...el('Locks').querySelectorAll('input:checked')].map(e=>e.value)};
        if(el('Visual').value==='axis')args.visual.axis='mid-height';
        else{
          const file=el('Reference').files[0];
          const prior=study?.comparison?.source.visual?.reference;
          check(file||prior,'Choose a silhouette PNG.');
          args.visual.reference=file?await upload(new Uint8Array(await file.arrayBuffer())):prior;
        }
      }
    }
    await display(await invoke(args));
  });
  el('Brief').oninput=()=>{el('Result').hidden=true;};
  bind('Load',async()=>display(await invoke({action:'recall',proposal:el('Key').value.trim()})));
  bind('Back',async()=>display(await invoke({action:'recall',proposal:study.revisionOf.proposal})));
  bind('Revise',async()=>{
    const critique=el('Note').value.trim();
    check(critique.length>=8,'Describe what to improve in this view.');
    message('Rebuilding with the same fit and position checks…');
    await display(await invoke({action:'refine',...choice(),critique,change:el('Change').value}));
  });
  bind('Zip',async()=>{
    const pick=choice().pick;
    message(await packageDownload({title:'Concept '+(pick+1),mechanism:study.candidates[pick]}));
  });
  bind('Save',async()=>{
    guard();
    const model=study.project&&choice().pick===study.preferred?
      (await call('design_model',{action:'open',project:study.project,revision:study.revision})).structuredContent:
      await invoke({action:'adopt',...choice(),title:el('Title').value.trim()||'Product study'});
    await open(model);
    panel.close();
  });
}
