'use strict';
// A fixed number of identical visits per crew-day. Priority order is preserved.
function schedule(count, crews, visits) {
  if (![count,crews,visits].every(Number.isSafeInteger) || count<0 || count>329 ||
      crews<1 || crews>30 || visits<1 || visits>24) throw Error('Invalid capacity');
  return Array.from({length:count},(_,i)=>({
    day:1+Math.floor(i/(crews*visits)),crew:1+i%crews,visit:1+Math.floor(i/crews)%visits
  }));
}
function model(s, count) {
  const initial=s.integration+s.training;
  const annual=count*s.rounds*s.cost+s.support;
  const gross=count*s.rounds*s.yield/100*s.loss;
  const net=gross-annual;
  const npvAt=r=>-initial+net/(1+r)+net/(1+r)**2+net/(1+r)**3;
  let irr=null;
  if(initial>0&&net>0){
    let low=-1, high=1;
    while(npvAt(high)>0) high*=2;
    for(let i=0;i<90;i++){
      const mid=(low+high)/2;
      if(npvAt(mid)>0)low=mid;else high=mid;
    }
    irr=(low+high)/2;
  }
  return {initial,annual,gross,net,irr,roi:initial+annual>0?(3*net-initial)/(initial+3*annual):null,
    npv:npvAt(s.discount/100), payback:net>0?initial/net:null,
    threshold:s.loss>0&&count>0?(annual+initial/3)/(count*s.rounds*s.loss)*100:null};
}
const assumptions=[
 ['integration','Setup & integration (₹)',120000,0,100000000],
 ['training','Training (₹)',30000,0,100000000],
 ['support','Annual support (₹)',48000,0,100000000],
 ['cost','Cost per visit (₹)',600,0,1000000],
 ['rounds','Rounds per year',12,1,365],
 ['loss','Loss per event (₹)',80000,0,10000000],
 ['yield','Events prevented per 100 visits',1,0,100,.1],
 ['discount','Discount rate (%)',10,0,100,.1]
];
const scenario=Object.fromEntries(assumptions.map(([k,,v])=>[k,v]));
const rupees=n=>new Intl.NumberFormat('en-IN',{style:'currency',currency:'INR',maximumFractionDigits:0}).format(n);
function minimumRate(value){
  return (Math.ceil(value*100-1e-10)/100).toFixed(2);
}
function business(){
  const count=Math.min(budget,scored.length);
  popup('Pilot economics',`<p>Illustrative assumptions for ${count} visits per round. Replace with local costs. Avoided events are hypothetical and independent of the priority scores.</p>
  <div class="fields">${assumptions.map(([key,label,,min,max,step=1])=>`<label>${label}<input type="number" id="s-${key}" value="${scenario[key]}" min="${min}" max="${max}" step="${step}" required></label>`).join('')}</div>
  <div id="economics" aria-live="polite"></div><div id="economicsSensitivity"></div><section id="executiveCashflow"></section><button class="secondary" id="restore">Reset assumptions</button> <button class="secondary" id="exportEconomics">Export executive summary CSV</button>`);
  function calculate(){
    const inputs=assumptions.map(([key])=>$('s-'+key));
    if(inputs.some(i=>!i.validity.valid)){
      $('economics').textContent='Enter a valid value in each field.';$('economicsSensitivity').textContent='';$('executiveCashflow').textContent='';$('exportEconomics').disabled=true;return;
    }
    inputs.forEach(i=>scenario[i.id.slice(2)]=i.valueAsNumber);
    const m=model(scenario,count);
    $('exportEconomics').disabled=false;
    executiveCashflow(m);
    $('economicsSensitivity').innerHTML='<h3>Scenario sensitivity</h3><p>Illustrative avoided-event assumptions, not model predictions.</p>'+[0.5,1,1.5].map((factor,i)=>{const yieldRate=Math.min(100,scenario.yield*factor);const result=model({...scenario,yield:yieldRate},count);return `<div class="line spread"><span>${['Conservative','Base','Optimistic'][i]} · ${yieldRate.toFixed(2)} events / 100 visits</span><strong>${rupees(result.npv)} NPV</strong></div>`;}).join('');
    const stat=(k,v)=>`<div class="line spread"><span>${k}</span><strong>${v}</strong></div>`;
    $('economics').innerHTML=`<div class="result"><div class="label">Three-year net present value</div>
    <div class="score">${rupees(m.npv)}</div>
    ${stat('Year 0 · build and training',rupees(-m.initial))}
    ${stat('Annual visit and support costs',rupees(m.annual))}
    ${stat('Annual assumed avoided loss',rupees(m.gross))}
    ${stat('Net flow each year · 1 to 3',rupees(m.net))}
    ${stat('Three-year ROI',m.roi===null?'Undefined':pct(m.roi))}
    ${stat('Annual IRR',m.irr===null?'Undefined':pct(m.irr))}
    ${stat('Simple payback',m.payback===null||m.payback>3?'Beyond horizon':m.payback.toFixed(2)+' years')}</div>
    <p>${m.threshold===null||m.threshold>100?'No feasible break-even under these inputs.':'To recover all undiscounted costs in three years, prevent at least '+minimumRate(m.threshold)+' events per 100 visits.'} Flat year-end flows, no residual value. ROI divides net gain by all costs.</p>`;
  }
  $('exportEconomics').onclick=()=>{
    if(assumptions.some(([key])=>!$('s-'+key).validity.valid))return;
    const m=model(scenario,count);
    const rows=[['Metric','Value'],['Scope',data.history_mode?'Private aggregate':'Synthetic demonstration'],['Visits per round',count],...assumptions.map(([k,label])=>[label,scenario[k]]),['Three-year NPV INR',m.npv],['Annual net INR',m.net],['Undiscounted break-even events per 100 visits',m.threshold??'Unavailable'],['Evidence','Illustrative assumptions; not validated savings']];
    const url=URL.createObjectURL(new Blob([planCsv(rows)],{type:'text/csv;charset=utf-8'}));
    const link=document.createElement('a');link.href=url;link.download='vidyutsentinel-pilot-economics.csv';link.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
  };
  $('restore').onclick=()=>{for(const [k,,v] of assumptions)$('s-'+k).value=v;calculate();};
  $('content').querySelector('.fields').oninput=calculate;
  calculate();
}
function historyChecks(folds){
  if(!folds?.length)return '<h3>History check unavailable</h3><p>No qualifying 30-day training window with over 20 known units and a repeat notification.</p>';
  return '<h3>Repeat notifications · top 20</h3><p>How many of the 20 selected units had another notification in the next 30 days? Each method uses only earlier training history. Higher counts mean more repeat notifications found. This does not measure failures.</p>'+
    folds.map(f=>`<div class="result"><strong>${esc(f.start)} to ${esc(f.end)}</strong>
      <p>${f.active} of ${f.eligible} previously known units had another notification.</p>
      <div class="line spread"><span>Most recent first</span><b>${f.recent} / 20</b></div>
      <div class="line spread"><span>Weighted history</span><b>${f.weighted} / 20</b></div>
      <div class="line spread"><span>${f.model==='fitted_snapshot'?'With anomaly adjustment':'No model fitted'}</span><b>${f.hybrid} / 20</b></div></div>`).join('')+
    '<p>Up to three windows. Periods without repeat records or with 20 or fewer known units are omitted. No loading or validation records are used.</p>';
}
function historyView(){
  const notes=data.fleet_notes;
  const evidence=notes?`<p>${notes.notifications} notifications · ${notes.missing_notes} missing notes</p>
    <div class="result">${Object.entries(notes.event_counts).map(([k,v])=>`<div class="line spread"><span>${esc(k)}</span><b>${v}</b></div>`).join('')}</div>
    <h3>Recurring work-note mentions</h3>${Object.entries(notes.keyword_mentions).sort((a,b)=>b[1]-a[1]).map(([k,v])=>`<div class="line spread"><span>${esc(k.replaceAll('_',' '))}</span><b>${v}</b></div>`).join('')||'<p>No positive mentions.</p>'}
    <p>Negated and ambiguous mentions are excluded. Mentions can overlap and do not confirm faults.</p>`:'<p>No maintenance history loaded. The current ranking uses peak loading and same-rating peers.</p>';
  popup('Maintenance history',`<p>${$('mode').textContent} · Fleet-level review</p>${data.history_mode?historyChecks(data.replay)+'<hr>':''}${evidence}<hr>
    <h3>Before dispatch</h3><p>Check the work order history and latest reading against the correct asset. Fleet-wide events cannot be attributed to individual transformers without verified links.</p>`);
}
function planCsv(table){
  function quote(value){
    let s=String(value);
    if(typeof value==='string' && (/^\s*[=+@-]/u.test(s)||/^[\t\r\n]/.test(s)))s="'"+s;
    return '"'+s.replaceAll('"','""')+'"';
  }
  return table.map(row=>row.map(quote).join(',')).join('\r\n')+'\r\n';
}
if(typeof module!=='undefined')module.exports={model,schedule,planCsv,compareSelection,minimumRate};

// Neither ranking is allowed to spend slots on missing evidence.
function compareSelection(rows,limit){
  const known=rows.filter(r=>Number.isFinite(r.hybrid_score));
  const base=known.slice().sort((a,b)=>b.engineering_score-a.engineering_score||
    (a.asset_id<b.asset_id?-1:a.asset_id>b.asset_id?1:0));
  const baseline=new Map(base.map((r,i)=>[r.asset_id,i+1]));
  const selected=known.slice(0,limit), ids=new Set(selected.map(r=>r.asset_id));
  const entered=selected.filter(r=>baseline.get(r.asset_id)>limit);
  const left=base.slice(0,limit).filter(r=>!ids.has(r.asset_id));
  const moved=selected.filter(r=>baseline.get(r.asset_id)!==r.rank);
  const next=known[limit];
  return {baseline,entered,left,moved,selected,next,retained:selected.length-entered.length};
}

function executiveCashflow(m){
 const flows=[-m.initial,m.net,m.net,m.net];
 const scale=Math.max(1,...flows.map(Math.abs));
 let cumulative=0;
 $('executiveCashflow').innerHTML='<h3>Cash-flow outlook</h3><p>Undiscounted illustrative cash flows. Negative amounts extend left of zero.</p>'+flows.map((v,i)=>{
  cumulative+=v;
  return '<div class="cashflow-row"><span>Year '+i+'</span><div class="cashflow-track" role="img" aria-label="'+rupees(v)+'"><i class="'+(v<0?'negative':'positive')+'" style="width:'+(Math.abs(v)/scale*50)+'%"></i></div><strong>'+rupees(v)+'</strong><small>Cumulative '+rupees(cumulative)+'</small></div>';
 }).join('')+'<p>Decision gate: '+(m.npv>0?'Positive illustrative NPV; validate assumptions in a controlled pilot.':'Non-positive illustrative NPV; revisit cost and avoided-event assumptions before investment.')+'</p>';
}
