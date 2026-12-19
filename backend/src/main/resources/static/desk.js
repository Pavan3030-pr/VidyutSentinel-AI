'use strict';
const $ = id => document.getElementById(id);
const esc = value => String(value).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const pct = n => (100*n).toFixed(1).replace(/\.0$/,'')+'%';
const offline = JSON.parse($('snapshot').textContent);
let data, rows, scored, unknown, budget=20, review=false, page=0, current;
const size=9;
let crews=2, visits=5;
const quantity=(n,word)=>n+' '+word+(n===1?'':'s');
$('business').onclick=business;
$('historyView').onclick=historyView;
const illustration = `<svg viewBox="0 0 160 150" fill="none" aria-hidden="true">
<defs><pattern id="mesh" width="14" height="14" patternUnits="userSpaceOnUse"><path d="M0 14V0H14" stroke="#dfd7ef" stroke-width="1"/></pattern>
<g id="post" stroke="#574378" stroke-linejoin="round" fill="#f9f6ff"><path d="M-3 0v-22h6V0Z"/><path d="M-5-6h10l-2-3h-6ZM-5-12h10l-2-3h-6ZM-5-18h10l-2-3h-6Z" fill="#ad9acc"/><path d="M-1-22v-5h2v5" fill="#f19043"/></g></defs>
<path fill="url(#mesh)" d="M5 0h155v150H5z"/><path d="M10 119l70-26 76 23-62 28Z" fill="#dcd1ef"/>
<g stroke="#564272" stroke-width="1.35" stroke-linejoin="round">
<path fill="#8e78b4" d="M26 115l45-18 61 19-44 18Z"/><path fill="#c5b4e1" d="M30 53l62 19v56l-62-20Z"/><path fill="#9882bc" d="M92 72l38-17v56l-38 17Z"/>
<path fill="#f7f3ff" d="M25 49l42-17 69 20-44 20Z"/><path fill="#a58ec4" d="M25 49v5l67 22 44-19v-5L92 72Z"/>
${Array.from({length:9},(_,i)=>`<path transform="translate(${i*6} ${i*1.9})" d="M36 60l-6 3v45l6-2z" fill="#f1eaff"/>`).join('')}
${Array.from({length:5},(_,i)=>`<path transform="translate(${i*6} ${-i*2.5})" d="M99 78l5 2v40l-5-1z" fill="#bba8dc"/>`).join('')}
<use href="#post" x="66" y="42"/><use href="#post" x="86" y="48"/><use href="#post" x="106" y="54"/>
<path d="M49 82l21 7v19l-21-7z" fill="#ffd797"/><path d="M61 87l-6 7 5 1-1 7 6-8-5-1Z" fill="#8d4123" stroke="none"/>
</g></svg>`;

function overview(){
  $('commandCenter').onclick=commandCenter;
  if(data.history_mode)return historySummary();
  const n=rows.length, over=scored.filter(a=>a.loading_score>1).length;
  const loads=scored.map(a=>a.loading_score).sort((a,b)=>b-a);
  const max=Math.max(1.2,...loads), y=56-53/max;
  const bars=Array.from({length:72},(_,i)=>{
    const value=loads[Math.floor(i*loads.length/72)]||0;
    const h=53*value/max;
    return `<rect x="${i*5}" y="${56-h}" width="3.5" height="${h}" rx="1" fill="${value>1?'#df733f':'#8b72cb'}"/>`;
  }).join('');
  $('summary').innerHTML=`<div class="metric"><span>Candidates</span><b>${n}</b><span>${scored.length} scored</span></div>
  <div class="metric"><span>Above rating</span><b class="hot">${over}</b><button id="showOver">View units →</button></div>
  <div class="metric"><span>Missing load</span><b>${unknown.length}</b><button id="showMissing">Review data →</button></div>
  <div class="curve"><div class="line spread"><strong>Peak loading</strong><span>High to low</span></div>
  <svg viewBox="0 0 360 58" preserveAspectRatio="none" role="img" aria-label="${over} units above rated capacity, dashed line at 100 percent">${bars}<path d="M0 ${y}H360" stroke="#6c5d70" stroke-dasharray="3 3"/></svg>
  <div class="line spread"><span>${loads.length?pct(loads[0])+' max':'No readings'}</span><span>– – 100% rated</span></div></div>`;
  $('showOver').onclick=()=>switchView(false,'over');
  $('showMissing').onclick=()=>switchView(true);
  $('missingCount').textContent=unknown.length;
  $('mode').textContent=data.data_mode==='private'?'Private · Offline':'Synthetic demo';
  const q=data.quality;
  if(q?.review_required || q?.monthly){
    $('caution').hidden=false;
    $('caution').textContent=`Check data before dispatch. ${q.missing_candidates} candidates lack readings, ${q.monthly?"dates use the confirmed May snapshot (exact age unknown)":q.older_than_30_days+" have readings over 30 days old"} and ${q.unmatched_rows} observations have no matching asset. ${q.blank_matched_rows} blank readings.`;
  }
}

function switchView(value,filter='all'){
  if($('modal').open)$('modal').close();
  review=value;
  $('query').value='';
  $('filter').value=filter;
  $('filter').hidden=review;
  $('gapFilter').hidden=!review;
  $('gapFilter').value='';
  $('resolutionFilter').hidden=!review;
  $('resolutionFilter').value='';
  $('queue').setAttribute('aria-pressed',!review);
  $('missing').setAttribute('aria-pressed',review);
  $('title').textContent=review?'Data review':'Inspection planner';
  syncNavigation();
  $('listTitle').textContent=review?(data.history_mode?'Missing evidence':'Missing readings'):'Priority queue';
  reset();
}
function reset(){ page=0;current=null;render(); }
function render(){
  readiness();
  const q=$('query').value.trim().toLowerCase(), f=$('filter').value;
  const list=(review?unknown:scored).filter(a=>a.asset_id.toLowerCase().includes(q) &&
     (!review || ((!$('gapFilter').value || gapCodes(a).includes($('gapFilter').value)) && (!$('resolutionFilter').value || String(reviewStates.get(a.asset_id)||0)===$('resolutionFilter').value))) &&
     (review || f==='all' || (f==='plan' && a.rank<=budget) ||
       (f==='over' && (data.history_mode?a.history_days>1:a.loading_score>1)) || (f==='under' && (data.history_mode?a.last_days!==null&&a.last_days<=90:a.loading_score<=1))));
  const start=page*size, visible=list.slice(start,start+size);
  if(!visible.includes(current)) current=visible[0];
  $('slots').textContent=budget;
  $('number').textContent=Math.min(scored.length,budget);
  $('items').innerHTML=visible.map((a,i)=>`<tr class="${a===current?'chosen':''}" data-index="${i}">
    <td>${review?'—':a.rank}</td>
    <td><button aria-pressed="${a===current}">${esc(a.asset_id)}</button></td>
    <td class="${a.loading_score>1?'hot':''}">${review?'Missing':data.history_mode?a.history_days:pct(a.loading_score)}</td>
    <td>${review?'—':`<span class="track"><i style="width:${a.hybrid_score}%"></i></span>${a.hybrid_score.toFixed(1)}`}</td>
    <td>${review?'Hold':a.rank<=budget?'<span class="tick">✓ In</span>':'—'}</td></tr>`).join('') ||
    '<tr><td class="empty" colspan="5">'+(review&&!unknown.length?'All candidates have readings.':'No matches. Try another ID or filter.')+'</td></tr>';
  document.querySelectorAll('tr[data-index]').forEach((tr,i)=>tr.onclick=()=>{
    current=visible[i];
    document.querySelectorAll('tr[data-index]').forEach(r=>{
      r.classList.toggle('chosen',r===tr);
      r.querySelector('button').setAttribute('aria-pressed',r===tr);
    });
    details();
    if(matchMedia('(max-width:850px)').matches){
      $('detail').focus({preventScroll:true});
      $('detail').scrollIntoView({block:'start'});
    }
  });
  $('count').textContent=list.length?`${start+1}–${start+visible.length} of ${list.length} transformers`:'0 transformers';
  $('prev').disabled=!start;
  $('next').disabled=start+size>=list.length;
  details();
}
function details(){
  const a=current;
  if(!a){$('detail').innerHTML='<div class="info">Select a transformer to inspect its evidence.</div>';return;}
  if(data.history_mode)return historyDetail(a);
  const name=esc(a.asset_id), ratio=a.loading_score;
  const frequency=data.stability?.times_selected?.[a.asset_id];
  $('detail').innerHTML=`<div class="art"><div class="eyebrow">Transformer</div><h2>${name}</h2>
    <strong>${review?'Needs a reading':'Rank '+a.rank+' of '+scored.length}</strong>${illustration}</div>
    <div class="info">${review?`<h2>Awaiting evidence</h2><p>Verify the asset ID and collect a dated peak reading. This unit stays outside the inspection plan until a reading is available.</p>`:
    `<div class="line spread"><div><div class="label">Priority score</div><span class="score">${a.hybrid_score.toFixed(1)}</span> <small>/ 100</small></div>
    <div><div class="label">Peak load</div><span class="score ${ratio>1?'hot':''}">${pct(ratio)}</span></div></div>
    <div class="breakdown"><i style="width:${a.engineering_score}%"></i><i style="width:${a.anomaly_bonus}%"></i></div>
    <div class="key">Engineering score <b>${a.engineering_score.toFixed(2)}</b></div>
    <div class="key orange">Anomaly adjustment <b>+${a.anomaly_bonus.toFixed(2)}</b></div>
    <hr><h3>Why this rank?</h3>
    <p>${ratio>1?'Peak demand exceeded rated capacity by '+pct(ratio-1)+'.':'Peak load stayed within rated capacity.'}
    ${a.reason_codes.includes('ABOVE_RATING_GROUP_MEDIAN')?'Loading was above the median for units of the same rating.':''}
    ${a.reason_codes.includes('ANOMALY_UNAVAILABLE')?'The anomaly model lacked a usable reference.':''}
    ${a.reason_codes.includes('LOW_LOAD_OUTLIER_REVIEW')?'Check the unusually low reading for telemetry errors.':''}</p>
    ${Number.isInteger(frequency)?`<p>Selected in ${frequency} of ${data.stability.trials} top-20 load stress tests.</p>`:''}
    <hr><h3>${a.rank<=budget?'In the inspection plan':'Outside the current plan'}</h3>
    <p>${a.rank<=budget?'Review the reading and service history before dispatch.':'Current capacity covers the first '+budget+' scored units.'}</p>` }
    ${evidenceVisual(a)}${evidenceTimeline(a)}${actionChecklist(a)}${review?resolutionControls(a):''}<button id="return" class="secondary">Back to queue ↑</button></div>`;
  $('return').onclick=()=>document.querySelector('tr.chosen button')?.focus();
  if(review)bindResolution(a);
}
function popup(title,html){
  const workspace=['Operations command center','Compare rankings','Inspection plan','Model intelligence','Data quality audit','Pilot economics','Maintenance history'].includes(title);
  syncNavigation(title);
  $('modal').classList.toggle('workspace-dialog',workspace);
  $('modal').classList.toggle('full-workspace',workspace);
  $('modal').querySelector('.close').setAttribute('aria-label',workspace?'Return to inspection workspace':'Close dialog');
  $('content').innerHTML='<h2 id="dialogTitle">'+title+'</h2>'+html;
  const dialog=$('modal');
  if(dialog.open && dialog.matches(':modal')===workspace)dialog.close();
  document.body.classList.toggle('module-open',workspace);
  if(!dialog.open){if(workspace)dialog.show();else dialog.showModal();}
  $('dialogTitle').tabIndex=-1;
  $('dialogTitle').focus({preventScroll:true});
}
function chooseBudget(){
  popup('Inspection capacity',`<p>Each slot covers one transformer. Units without scoring evidence stay in data review.</p>
  <label>Available slots <input type="number" id="custom" min="1" max="${rows.length}" value="${budget}"></label>
  <input id="slider" aria-label="Available inspections" type="range" min="1" max="${rows.length}" value="${budget}">
  <div class="fields">
    <label>Available crews<input id="crews" type="number" value="${crews}" min="1" max="30" required></label>
    <label>Visits per crew per day<input id="visits" type="number" value="${visits}" min="1" max="24" required></label>
  </div>
  <div role="status" id="preview"></div><button id="apply" class="primary">Apply capacity</button>`);
  function update(){
    const n=$('custom').valueAsNumber, valid=Number.isInteger(n)&&n>=1&&n<=rows.length;
    $('apply').disabled=!valid;
    if(!$('crews').validity.valid||!$('visits').validity.valid){
      $('apply').disabled=true;
      $('preview').textContent='Use 1–30 crews and 1–24 daily visits per crew.';return;
    }
    if(!valid){$('preview').textContent='Enter a whole number from 1 to '+rows.length;return;}
    $('slider').value=n;
    const selected=scored.slice(0,n);
    const days=Math.ceil(selected.length/($('crews').valueAsNumber*$('visits').valueAsNumber));
    $('preview').textContent=`${quantity(days,'workday')} · ${selected.length} selected · ${data.history_mode?selected.filter(a=>a.history_days>1).length+' repeat histories':selected.filter(a=>a.loading_score>1).length+' above rating'} · ${n-selected.length} unfilled`;
  }
  $('slider').oninput=()=>{$('custom').value=$('slider').value;update();};
  $('custom').oninput=$('crews').oninput=$('visits').oninput=update;
  $('apply').onclick=()=>{crews=$('crews').valueAsNumber;visits=$('visits').valueAsNumber;budget=$('custom').valueAsNumber;$('modal').close();switchView(false,'plan');};
  update();
}
async function api(path){
  const r=await fetch('/api/v1/'+path,{signal:AbortSignal.timeout(12000)});
  if(!r.ok) throw Error();
  return r.json();
}
async function reviewPlan(){
  popup('Inspection plan','<p role="status" class="loading-message">Checking selections…</p>');
  const n=budget;
  const expected=scored.slice(0,n);
  const anchor=$('content').firstChild;
  try{
    const selected=offline?expected:(await api('inspection-plan?budget='+n)).selected;
    if(!anchor.isConnected||!$('modal').open)return;
    if(selected.length!==expected.length || selected.some((x,i)=>x.asset_id!==expected[i].asset_id||x.hybrid_score!==expected[i].hybrid_score)) throw Error();
    const shifts=schedule(selected.length,crews,visits);
    const days=shifts.length?shifts[shifts.length-1].day:0;
    const tie=n<scored.length && scored[n-1].hybrid_score===scored[n].hybrid_score;
    $('content').insertAdjacentHTML('beforeend',`<p>${$('mode').textContent} · All candidates, independent of search filters</p>
    <h3>${selected.length} selected out of ${quantity(n,'slot')}</h3><p>${data.history_mode?selected.filter(a=>a.history_days>1).length+' repeat histories':selected.filter(a=>a.loading_score>1).length+' above rating'} · ${unknown.length} need evidence · ${n-selected.length} unfilled</p>
    ${tie?'<p class="hot">Equal scores at the cutoff. Asset ID breaks the tie. Review before dispatch.</p>':''}
    <div class="result"><strong>${quantity(days,'workday')} · ${quantity(crews,'crew')}</strong>
    <p>Up to ${quantity(visits,'visit')} per crew daily. Assignments balance visit counts in priority order. Travel and shift constraints require local review.</p>
    <p>Estimated visit cost · ${rupees(selected.length*scenario.cost)} at ${rupees(scenario.cost)} each</p></div>
    <section id="roster"></section><section id="inspectionTracker"></section>
    <p>Export a review copy or print it to PDF. This action does not dispatch a crew.</p>
    <button class="primary" id="print" ${selected.length?'':'disabled'}>Print plan / Save PDF</button>
    <button class="secondary" id="csv" ${selected.length?'':'disabled'}>Save CSV</button>
    <button class="textlink" id="see">View selected units →</button>`);
    anchor.nextElementSibling.remove();
    crewSheet(selected,shifts);
    inspectionTracker(selected,shifts);
    $('see').onclick=()=>{$('modal').close();switchView(false,'plan');};
    $('csv').onclick=()=>{
      const table=[['Source','Rank','Transformer ID',data.history_mode?'Event days':'Peak load (%)','Priority','Day','Crew','Visit','Approval']];
      selected.forEach((a,i)=>table.push([$('mode').textContent,a.rank,a.asset_id,data.history_mode?a.history_days:(a.loading_score*100).toFixed(2),a.hybrid_score.toFixed(2),shifts[i].day,shifts[i].crew,shifts[i].visit,'Engineer review required']));
      const href=URL.createObjectURL(new Blob(['\ufeff'+planCsv(table)],{type:'text/csv;charset=utf-8'}));
      const link=document.createElement('a');
      link.href=href;link.download=(offline?'private':'demo')+'-inspection-plan.csv';
      link.click();setTimeout(()=>URL.revokeObjectURL(href),30000);
    };
    $('print').onclick=()=>{
      $('paper').innerHTML=`<h1>Inspection plan</h1><p>${$('mode').textContent} · ${selected.length} of ${quantity(n,'slot')} · Engineer review required</p><p>${tie?'Tied priority at the cutoff. ':''}Relative scores are not failure probabilities.</p><table><thead><tr><th>Rank</th><th>Transformer</th><th>${data.history_mode?'Event days':'Peak'}</th><th>Priority</th><th>Day / crew / visit</th><th>Checked</th></tr></thead><tbody>${selected.map((a,i)=>`<tr><td>${a.rank}</td><td>${esc(a.asset_id)}</td><td>${data.history_mode?a.history_days:pct(a.loading_score)}</td><td>${a.hybrid_score.toFixed(2)}</td><td>${shifts[i].day} / ${shifts[i].crew} / ${shifts[i].visit}</td><td>□</td></tr>`).join('')}</tbody></table>`;
      $('modal').close();window.print();
    };
  }catch{if(anchor.isConnected&&$('modal').open){anchor.nextElementSibling?.remove();$('content').insertAdjacentHTML('beforeend','<div class="recovery" role="alert"><h3>Plan verification unavailable</h3><p>No unverified plan can be exported. Retry the check or return to the queue.</p><button id="retryPlan" class="primary">Retry verification</button> <button id="cancelPlan" class="secondary">Return to queue</button></div>');$('retryPlan').onclick=reviewPlan;$('cancelPlan').onclick=()=>{$('modal').close();switchView(false);};}}
}
$('queue').onclick=()=>switchView(false);
$('missing').onclick=()=>switchView(true);
$('filter').onchange=reset;
$('query').oninput=reset;
$('prev').onclick=()=>{page--;render();};
$('next').onclick=()=>{page++;render();};
$('budget').onclick=chooseBudget;
$('review').onclick=reviewPlan;
$('compare').onclick=comparePlan;
$('guide').onclick=()=>popup('How ranking works',`<h3>Relative priority</h3><p>Peak load divided by rated capacity gives the loading ratio. With at least three observed peers, the engineering score combines loading (80%) with excess over the peer median (20%).</p>
<h3>Anomaly adjustment</h3><p>Isolation Forest compares loading across the observed fleet. Above 80% loading it can add up to 15% of the remaining score range. Ties use asset ID.</p>
<h3>Limits</h3><p>Scores order inspections. They do not estimate failure probability or confirm a fault. Missing peaks remain unscored. Engineer approval is required.</p>
${data.data_mode==="private"?`<p>Cutoff ${esc(data.cutoff)}. The stress test adjusts peaks by up to 5% across eight scenarios. It measures shortlist stability only.</p>`:'<p>All demo readings and IDs are generated.</p>'}`);
async function start(){
  try{
    document.querySelectorAll('header nav button,#guide').forEach(b=>b.disabled=true);
    $('state').setAttribute('aria-busy','true');
    data=offline||await api('transformers');
    rows=data.ranking;
    if(!Array.isArray(rows)||!rows.length||(!offline&&data.data_mode!=='synthetic'))throw Error();
    scored=rows.filter(a=>a.hybrid_score!==null);
    unknown=rows.filter(a=>a.hybrid_score===null);
    overview();
    initGapFilters();
    const params=new URLSearchParams(location.search);
    const c=Number(params.get('crews')), v=Number(params.get('visits'));
    if(!offline && params.get('view')==='missing') switchView(true);
    else if(!offline && Number.isInteger(c)&&c>=1&&c<=12&&Number.isInteger(v)&&v>=1&&v<=10&&c*v<=rows.length){
      crews=c;visits=v;budget=c*v;
      switchView(false,'plan');
    }else render();
    document.querySelectorAll('header nav button,#guide').forEach(b=>b.disabled=false);
    $('state').setAttribute('aria-busy','false');
    $('state').hidden=true;$('desk').hidden=false;
  }catch{
    $('state').setAttribute('aria-busy','false');
    $('state').innerHTML='<div class="recovery"><h2>Rankings unavailable</h2><p>'+ (offline?'This private report could not be opened. Regenerate it using the local validator.':'The ranking service did not return a valid response. Check your connection and try again.')+'</p><button class="primary" id="retry">Retry</button></div>';
    $('retry').onclick=()=>location.reload();
  }
}
const gapLabels={NO_MATCHING_HISTORY:'No matching history',MISSING_NOTIFICATION_DATE:'Missing notification date',POST_CUTOFF_HISTORY:'Post-cutoff history',NO_LINKED_LOADING:'No verified loading link',MISSING_READING:'Missing reading'};
const reviewStates=new Map();
$('modal').addEventListener('close',()=>{if(!$('modal').open){document.body.classList.remove('module-open');syncNavigation();}});
document.addEventListener('keydown',event=>{const dialog=$('modal');if(event.key==='Escape'&&dialog.open&&!dialog.matches(':modal')){event.preventDefault();dialog.close();}});
start();

function historySummary(){
  $('historyView').textContent='History & checks';
  const qualityButton=document.createElement('button');
  qualityButton.textContent='Data quality';
  qualityButton.id='qualityAudit';
  qualityButton.onclick=qualityAudit;
  $('historyView').after(qualityButton);
  const modelButton=document.createElement('button');
  modelButton.id='modelNavigation';
  modelButton.textContent='Model intelligence';
  modelButton.onclick=modelIntelligence;
  qualityButton.after(modelButton);
  const repeat=scored.filter(a=>a.history_days>1).length;
  const recent=scored.filter(a=>a.last_days!==null&&a.last_days<=90).length;
  $('mode').textContent='Private · Offline';
  $('missingCount').textContent=unknown.length;
  $('summary').innerHTML=`<div class="metric"><span>Candidates</span><b>${rows.length}</b><span>${scored.length} scored</span></div>
  <div class="metric"><span>Repeat history</span><b>${repeat}</b><span>Multiple days</span></div>
  <div class="metric"><span>Recent activity</span><b>${recent}</b><span>Last 90 days</span></div>
  <div class="curve"><strong>Evidence through ${esc(data.cutoff)}</strong><p>${data.fleet_notes.notifications} training notifications · ${data.excluded_future} later records excluded. ${data.fleet_loading_keys?data.fleet_above+' of '+data.fleet_loading_keys+' separate loading keys above rating.':''}</p></div>`;
  $('filter').options[1].textContent='Repeat history';
  $('filter').options[2].textContent='Recent activity';
  document.querySelector('thead th:nth-child(3)').textContent='Event days';
  $('caution').hidden=false;
  $('caution').textContent=(data.linked_loads?`Matched load readings for ${data.linked_loads} candidates using the shared ID. `:'No common loading ID confirmed. Individual scores use maintenance history only. ')+
   `${unknown.length} candidates without evidence are in Data review. ${data.fleet_notes.event_counts.unclassified||0} notifications have unclassified event types. No failure probabilities have been validated.`;
  const issues=data.input_issues||{};
  const labels={history_id:'maintenance IDs',history_date:'maintenance dates',reading_date:'reading dates',reading_value:'load or capacity values',fleet_id:'fleet IDs',reading_id:'reading IDs'};
  const omitted=Object.entries(issues).map(([k,n])=>n+' '+labels[k]);
  if(omitted.length)$('caution').textContent+=' Excluded from the affected calculations due to invalid or missing fields — '+omitted.join(', ')+'. Check source coverage before dispatch.';
  $('guide').onclick=()=>popup('History ranking',`<p>Each active day contributes its strongest event. Breakdown, corrective, preventive and unclassified events carry weights of 1, 0.55, 0.05 and 0.12. Each detected, non-negated note category adds 0.05 up to 0.20. Evidence halves every 90 days.</p>
    <p>The sum is divided by one plus itself. Where a shared ID links loading, its normalized ratio contributes 35% of the base score. Other units use history alone. An Isolation Forest fitted to day counts, recency and weighted activity can add up to 10% of the remaining range.</p>
    <p>These are screening assumptions. Verify event coding, dates and identity before field use. The validation partition is untouched.</p>`);
}
function modelIntelligence(){
  const fmt=n=>Number.isFinite(n)?(100*n).toFixed(1)+'%':'Unavailable';
  const folds=data.replay||[];
  const labels={recent:'Recency',weighted:'Engineering',hybrid:'Hybrid AI',frequency:'Frequency',frequency_blend:'Frequency blend',activity_rate:'Exposure-normalized activity'};
  const benchmark=folds.map(f=>`<h3>${esc(f.start)} to ${esc(f.end)}</h3><p>${f.eligible} eligible · ${f.active} repeat-notification assets</p>${f.skip_reason?'<p>'+esc(f.skip_reason)+'</p>':f.winner?'<p>Observed NDCG@20 leader: '+esc(labels[f.winner]||f.winner)+'. Exploratory result, not independent validation.</p>':''}<div class="compareGrid"><b>Method / budget</b><b>Precision / recall</b><b>NDCG</b>${Object.entries(f.benchmark||{}).flatMap(([name,items])=>items.map(m=>`<span>${esc(labels[name]||name)} · ${m.k}</span><span>${fmt(m.precision)} / ${fmt(m.recall)}</span><strong>${fmt(m.ndcg)}</strong>`)).join('')}</div>`).join('');
  const stability=(data.stability||[]).map(s=>`<span>Top ${s.k}</span><span>${s.overlap} shared</span><strong>${fmt(s.jaccard)}</strong>`).join('');
  const sensitivity=(data.sensitivity||[]).flatMap(s=>s.comparisons.map(m=>`<span>${esc(s.label)} · ${m.k}</span><span>${m.overlap} shared</span><strong>${fmt(m.jaccard)}</strong>`)).join('');
  const policy=data.model_selection;
  const gate=policy?`<h3>Model promotion gate</h3><p>Exploratory leader: ${esc(labels[policy.exploratory_leader]||'Unavailable')}. ${policy.eligible_windows} eligible windows · ${policy.positive_proxy_events} positive proxy observations. Current ranking: ${esc(labels[policy.production]||policy.production)}. ${esc(policy.reason)}</p>`:'';
  popup('Model intelligence',`<p>Historical repeat-notification proxy, not verified breakdown prediction. Only earlier history defines each fold.</p>${gate}<h3>Interactive benchmark explorer</h3><section id="benchmarkExplorer"></section><h3>Temporal benchmarks</h3>${benchmark||'<p>No eligible historical folds.</p>'}<h3>Ranking agreement</h3><div class="compareGrid"><b>Budget</b><b>Overlap</b><b>Jaccard</b>${stability}</div><h3>Scoring sensitivity</h3>${data.linked_loads?'<p>Loading sensitivity applies only to linked candidates.</p>':'<p>Loading weight scenarios are inactive: no verified loading links. Identical selections do not establish robustness.</p>'}<div class="compareGrid"><b>Scenario / budget</b><b>Overlap</b><b>Jaccard</b>${sensitivity}</div><p>Agreement measures selection similarity, not accuracy. Scenarios are engineering assumptions.</p>`);
  benchmarkExplorer(folds,labels);
}
function historyDetail(a){
  $('detail').innerHTML=`<div class="art"><div class="eyebrow">Transformer</div><h2>${esc(a.asset_id)}</h2>
    <strong>${review?'Needs evidence':'Rank '+a.rank+' of '+scored.length}</strong>${illustration}</div>
    <div class="info">${review?'<h2>Evidence unavailable</h2><p>Verify the asset history before scheduling. No missing reading is treated as zero.</p>':
    `<div class="label">Priority score</div><span class="score">${a.hybrid_score.toFixed(1)}</span> / 100
    <div class="key">Base score <b>${a.engineering_score.toFixed(2)}</b></div>
    <div class="key orange">Anomaly adjustment <b>+${a.anomaly_bonus.toFixed(2)}</b></div>
    <p>Evidence coverage: ${esc(a.evidence_confidence||"not recorded")}. Not a failure probability.</p><hr><h3>Maintenance evidence</h3><p>${a.history_days} distinct event days. ${a.last_days===null?'No recent record.':'Last event '+a.last_days+' days before cutoff.'}</p>
    ${a.recent_activity?.length?'<h3>Latest activity</h3>'+a.recent_activity.map(d=>`<div class="activity"><span>${esc(d.date)}</span><b>Weight ${d.weight.toFixed(2)}</b></div>`).join('')+'<p>Strongest event per day, before the age adjustment.</p>':''}
    <p>${a.loading_score===null?'No linked peak reading.':'Peak load '+pct(a.loading_score)+' of rating.'}</p>
    <hr><h3>${a.rank<=budget?'In the inspection plan':'Outside the current plan'}</h3><p>Review the latest work order and confirm the current condition before dispatch.</p>`}
    ${review&&a.reason_codes?.length?'<h3>Evidence gaps</h3>'+a.reason_codes.map(code=>'<p>'+esc(({NO_MATCHING_HISTORY:'No matching maintenance history',MISSING_NOTIFICATION_DATE:'Missing notification date',POST_CUTOFF_HISTORY:'History after forecast cutoff',NO_LINKED_LOADING:'No verified loading link'})[code]||code)+'</p>').join(''):''}
    ${evidenceVisual(a)}${evidenceTimeline(a)}${actionChecklist(a)}${review?resolutionControls(a):''}<button id="return" class="secondary">Back to queue ↑</button></div>`;
  $('return').onclick=()=>document.querySelector('tr.chosen button')?.focus();
  if(review)bindResolution(a);
}

function evaluationPanel(){
  const e=data.evaluation;
  if(!e?.by_budget?.['20']?.base)return '<p class="fine">No verified breakdown results for this report. Changes in rank alone cannot establish accuracy.</p>';
  const format=n=>n==null?'Unavailable':(100*n).toFixed(1)+'%';
  const scores=e.by_budget['20'], h=scores.hybrid, b=scores.base;
  return `<section class="verified"><h3>Breakdown outcomes · fixed top 20</h3>
  <p>${esc(e.window[0])} to ${esc(e.window[1])} · User-supplied labels</p>
  <div class="compareGrid"><b>Measure</b><b>Base</b><b>Adjusted</b>
  <span>Hits</span><strong>${b.hits}</strong><strong>${h.hits}</strong>
  <span>Precision</span><strong>${format(b.precision)}</strong><strong>${format(h.precision)}</strong>
  <span>Recall</span><strong>${format(b.recall)}</strong><strong>${format(h.recall)}</strong>
  <span>NDCG</span><strong>${format(b.ndcg)}</strong><strong>${format(h.ndcg)}</strong></div>
  <p>${h.inspected} inspected · ${h.positives} total breakdowns, including ${h.unscored_positives} among unscored units. Recall includes those misses. NDCG gives more credit for earlier hits.</p>
  <p>Fixed evaluation budget, independent of your current plan. Ranking checksum ${esc(data.ranking_digest.slice(0,12))}</p></section>`;
}
function comparePlan(){
  const {baseline,entered,left,moved,selected,next,retained}=compareSelection(rows,budget);
  function changes(title,items){
    if(!items.length)return '';
    return `<h3>${title}</h3><div class="compareGrid"><b>Transformer</b><b>Base rank</b><b>New rank</b>
      ${items.map(r=>`<button class="jump" data-rank="${r.rank}">${esc(r.asset_id)}</button><span>${baseline.get(r.asset_id)}</span><strong>${r.rank}</strong>`).join('')}</div>`;
  }
  const last=selected.at(-1);
  popup('Compare rankings',`<p>Same ${quantity(budget,'slot')}, same readings. The base ranking removes the anomaly adjustment. Ties use transformer ID.</p>
    <div class="compareGrid stats"><strong>${retained}</strong><strong>${entered.length}</strong><strong>${moved.length}</strong><span>In both</span><span>New picks</span><span>Rank shifts¹</span></div>
    <p>¹ Selected units whose position changed, including new picks. ${unknown.length} with missing evidence stay out of both lists.</p>
    ${last&&next?`<div class="result"><b>At the inspection cutoff</b><p>Last in · ${esc(last.asset_id)} (${last.hybrid_score.toFixed(3)})<br>Next out · ${esc(next.asset_id)} (${next.hybrid_score.toFixed(3)})</p><p>${last.hybrid_score===next.hybrid_score?'Exact tie. Review both records.':'Score gap '+(last.hybrid_score-next.hybrid_score).toFixed(3)+' points. Scores are relative priorities.'}</p></div>`:'<p>All scored units fit within capacity.</p>'}
    ${changes('Added by the adjustment',entered)}${changes('Moved outside the plan',left)}
    ${changes('Largest shifts within the plan',moved.filter(r=>baseline.get(r.asset_id)<=budget).sort((a,b)=>Math.abs(b.rank-baseline.get(b.asset_id))-Math.abs(a.rank-baseline.get(a.asset_id))).slice(0,5))}
    ${evaluationPanel()}`);
  $('content').querySelectorAll('.jump').forEach(btn=>btn.onclick=()=>{
    const target=scored[Number(btn.dataset.rank)-1];
    $('modal').close();switchView(false);
    page=Math.floor((target.rank-1)/size);current=target;render();
    $('detail').focus();
  });
}
function crewSheet(selected,shifts){
  const count=Math.min(crews,selected.length);
  if(!count)return;
  $('roster').innerHTML=`<label for="crewPick">Crew schedule</label>
    <select id="crewPick">${Array.from({length:count},(_,i)=>`<option value="${i+1}">Crew ${i+1}</option>`).join('')}</select>
    <div id="crewList" tabindex="0" role="region" aria-label="Assigned visits"></div>
    <p>CSV and PDF include every crew.</p>`;
  const show=()=>{
    const crew=Number($('crewPick').value);
    $('crewList').innerHTML=selected.map((r,i)=>shifts[i].crew===crew?
      `<div><span>Day ${shifts[i].day} · Visit ${shifts[i].visit}</span><b>${esc(r.asset_id)}</b></div>`:'').join('');
    $('crewList').scrollTop=0;
  };
  $('crewPick').onchange=show;show();
}

function qualityAudit(){
  const d=data.coverage_diagnostics||{};
  const metrics=[
    ['Candidate cohort',rows.length],['Scored candidates',scored.length],
    ['Awaiting evidence',unknown.length],['Training records',d.training_rows],
    ['Missing notification dates',d.missing_dates],['Unparseable notification dates',d.unparseable_dates],
    ['Invalid maintenance IDs (all rows)',d.invalid_ids_all_rows],
    ['Alternative start dates before cutoff (candidate rows)',d.malfunct_start_candidate_before_cutoff],
    ['Alternative end dates before cutoff (candidate rows)',d.malfunct_end_candidate_before_cutoff],
    ['Excluded future notifications',data.excluded_future],
    ['Candidates with linked loading',data.linked_loads],
    ['Training rows reconciled',d.history_disposition_reconciled],['Accepted candidate notifications',d.history_disposition_accepted_candidate??0],['Accepted non-candidate notifications',d.history_disposition_accepted_non_candidate??0],['Quarantined date rows',d.history_disposition_missing_or_invalid_date??0],['Quarantined identity rows',d.history_disposition_invalid_id??0],['Loading rows received',d.loading_rows??0],['Loading rows reconciled',d.loading_disposition_reconciled],['Valid measurements',d.loading_disposition_valid_measurement??0],['Future measurements',d.loading_disposition_future??0],['Invalid measurement dates',d.loading_disposition_invalid_date??0],['Invalid measurement values',d.loading_disposition_invalid_value??0],['Verified crosswalk entries',d.crosswalk_entries],['Crosswalk entries without eligible readings',d.crosswalk_entries_without_eligible_reading]
  ];
  popup('Data quality audit',`<p>Private evidence snapshot through ${esc(data.cutoff)}. Counts are not failure predictions.</p>
    <div class="result"><strong>${pct(scored.length/rows.length)} evidence coverage</strong>
    <p>${scored.length} scored / ${rows.length} candidates</p>
    <progress aria-label="Scoring evidence coverage" value="${scored.length}" max="${rows.length}"></progress></div>
    <div class="key"><b>Audit measure</b><b>Count</b></div>
    ${metrics.map(([label,n])=>`<div class="key">${esc(label)}<b>${Number.isInteger(n)?n:'Not recorded'}</b></div>`).join('')}
    <h3>Required remediation</h3><p>Verify the maintenance-to-loading crosswalk with the utility. Confirm when alternative timestamps became available before using them in a forecast. Missing evidence is never zero risk.</p>
    <button class="secondary" id="qualityReview">Open data review</button>`);
  $('qualityReview').onclick=()=>{$('modal').close();switchView(true);};
}

function readiness(){
  const selected=Math.min(budget,scored.length);
  const coverage=rows.length?scored.length/rows.length:0;
  $('readiness').innerHTML=`<div><span class="eyebrow">Evidence readiness</span><strong>${pct(coverage)}</strong><progress aria-label="Evidence coverage" value="${scored.length}" max="${rows.length||1}"></progress></div><div><span class="eyebrow">Proposed inspections</span><strong>${selected} / ${budget}</strong><p>${budget-selected} unfilled slots</p></div><div><span class="eyebrow">Data review</span><strong>${unknown.length}</strong><button id="readinessReview">Resolve evidence gaps →</button></div>`;
  $('readinessReview').onclick=()=>switchView(true);
}
function commandCenter(){
  const selected=Math.min(budget,scored.length), coverage=rows.length?scored.length/rows.length:0;
  const dual=rows.filter(r=>r.evidence_sources===2).length;
  popup('Operations command center',`<p>${data.history_mode?'Private maintenance evidence':'Synthetic loading demonstration'} · Engineer approval required</p><div class="compareGrid stats"><strong>${rows.length}</strong><strong>${pct(coverage)}</strong><strong>${selected}</strong><span>Fleet candidates</span><span>Evidence coverage</span><span>Proposed visits</span></div><section class="ops-distribution"><h3>Fleet evidence distribution</h3><div class="fleet-band" role="img" aria-label="${scored.length} scored, ${unknown.length} awaiting evidence"><span style="width:${coverage*100}%"></span><span style="width:${(1-coverage)*100}%"></span></div><div class="line spread"><span>${scored.length} scored</span><span>${unknown.length} awaiting evidence</span></div><p>Unscored assets remain outside the proposed inspection list.</p></section><h3>Operational readiness</h3><div class="key">Unscored candidates <b>${unknown.length}</b></div><div class="key">Unfilled slots <b>${budget-selected}</b></div>${data.history_mode?`<div class="key">Dual-source evidence <b>${dual}</b></div>`:''}<h3>Shift readiness</h3><div class="ops-shift"><div><span>Daily capacity</span><strong>${crews*visits} visits</strong></div><div><span>Workdays required</span><strong>${Math.ceil(selected/(crews*visits))}</strong></div><div><span>Available crews</span><strong>${crews}</strong></div></div><h3>Priority review</h3><ol class="ops-priority">${scored.slice(0,5).map(a=>'<li><button class="secondary" data-ops-asset="'+a.rank+'">'+esc(a.asset_id)+'</button><span>'+a.hybrid_score.toFixed(1)+' points</span></li>').join('')||'<li>No scored candidates available.</li>'}</ol><h3>Next actions</h3><div class="ops-actions"><button class="secondary" id="opsQueue">Inspect priority queue</button><button class="secondary" id="opsReview">Resolve missing evidence</button><button class="secondary" id="opsPlan">Review crew plan</button><button class="secondary" id="opsEconomics">Pilot economics</button></div><p>Priority scores are screening signals, not validated failure probabilities.</p>`);
  const go=fn=>()=>{$('modal').close();fn();};
  document.querySelectorAll('[data-ops-asset]').forEach(button=>button.onclick=go(()=>{switchView(false);$('query').value=scored.find(a=>a.rank===Number(button.dataset.opsAsset)).asset_id;reset();$('detail').focus();}));
  $('opsQueue').onclick=go(()=>switchView(false));
  $('opsReview').onclick=go(()=>switchView(true));
  $('opsPlan').onclick=go(()=>$('review').click());
  $('opsEconomics').onclick=go(business);
}

function actionChecklist(a){
  const actions=review?(data.history_mode?['Confirm the maintenance identifier against the asset register.','Obtain dated work records and a verified loading link.']:['Confirm the asset identifier.','Collect a dated peak reading and rated capacity.']):data.history_mode?['Review recent work orders and repeat notifications.','Confirm current loading and physical condition with the utility.']:['Confirm the reading and rated capacity.','Review service history and telemetry quality.'];
  if(!review)actions.push('Have a qualified engineer approve the inspection scope before dispatch.');
  return '<section class="action-checklist"><h3>Recommended next actions</h3><ol>'+actions.map(x=>'<li>'+esc(x)+'</li>').join('')+'</ol><p>Suggested review steps, not an automatic dispatch or diagnosis.</p></section>';
}

function evidenceVisual(a){
  if(review)return '';
  const safe=n=>Number.isFinite(n)?Math.max(0,Math.min(100,n)):0;
  const bar=(label,value,display)=>'<div class="evidence-bar"><div><span>'+esc(label)+'</span><strong>'+esc(display)+'</strong></div><progress aria-label="'+esc(label)+'" max="100" value="'+safe(value)+'"></progress></div>';
  const parts=a.feature_contributions;
  let html='<section class="evidence-visual"><h3>Evidence breakdown</h3><p>Measured inputs and score components, not failure probabilities.</p>';
  if(parts){
    html+=bar('Maintenance contribution',parts.history_pressure,parts.history_pressure.toFixed(2)+' points');
    html+=bar('Loading contribution',parts.loading_pressure,parts.loading_pressure.toFixed(2)+' points');
  }else{
    html+=bar('Engineering contribution',a.engineering_score,a.engineering_score.toFixed(2)+' points');
  }
  html+=bar('Anomaly adjustment',a.anomaly_bonus,a.anomaly_bonus.toFixed(2)+' points');
  if(Number.isFinite(a.loading_score)){
    const ratio=a.loading_score*100;
    html+=bar('Peak load relative to rating',ratio/2,pct(a.loading_score))+'<p>Load scale: 0–200% of rated capacity; values above scale are capped visually.</p>';
  }
  return html+'</section>';
}

function evidenceTimeline(a){
 const events=Array.isArray(a.recent_activity)?a.recent_activity.filter(d=>Number.isFinite(d.weight)&&typeof d.date==='string').slice().sort((x,y)=>y.date.localeCompare(x.date)):[];
 const cutoff=data.cutoff||data.as_of||data.forecast_cutoff;
 const note=cutoff&&typeof cutoff==='string'?'<p>Report cutoff: '+esc(cutoff)+'</p>':'';
 if(!events.length)return '<section class="evidence-timeline"><h3>Evidence timeline</h3>'+note+'<p>No dated maintenance events are available in this report. A timeline cannot be inferred from a peak reading.</p></section>';
 const max=Math.max(1,...events.map(d=>d.weight));
 return '<section class="evidence-timeline"><h3>Evidence timeline</h3>'+note+'<p>Recorded event-day weights, not failure probabilities.</p><ol>'+events.map(d=>'<li><details><summary><span>'+esc(d.date)+'</span><strong>Weight '+d.weight.toFixed(2)+'</strong></summary><progress aria-label="Relative event weight" max="'+max+'" value="'+Math.max(0,d.weight)+'"></progress><p>Recorded maintenance evidence before the scoring cutoff; verify the source work order.</p></details></li>').join('')+'</ol></section>';
}

const sessionInspectionStates=new Map();
function inspectionTracker(selected,shifts){
 const target=$('inspectionTracker');
 const scope=JSON.stringify([data.data_mode,data.cutoff||null,selected.map(a=>a.asset_id),crews,visits]);
 if(!sessionInspectionStates.has(scope))sessionInspectionStates.set(scope,new Map());
 const states=sessionInspectionStates.get(scope);
 const options=['Proposed','Ready for review','Inspected','Follow-up required'];
 target.innerHTML='<h3>Inspection lifecycle</h3><p>Local session tracking only. Status changes do not dispatch crews, verify outcomes or persist after reload.</p><label>Filter status <select id="trackingFilter"><option value="">All statuses</option>'+options.map((s,i)=>'<option value="'+i+'">'+s+'</option>').join('')+'</select></label><p id="trackingSummary" role="status"></p><div id="trackingRows"></div><button id="trackingExport" class="secondary">Export status register</button>';
 function draw(){
   const filter=$('trackingFilter').value;
   $('trackingSummary').textContent=options.map((s,i)=>s+': '+selected.filter(a=>(states.get(a.asset_id)||0)===i).length).join(' · ');
   $('trackingRows').innerHTML=selected.map((a,i)=>{
     const status=states.get(a.asset_id)||0;
     if(filter!==''&&Number(filter)!==status)return '';
     return '<label class="tracking-row"><span>'+esc(a.asset_id)+' · Day '+shifts[i].day+' / Crew '+shifts[i].crew+'</span><select aria-label="Inspection status for '+esc(a.asset_id).replaceAll('"','&quot;')+'" data-track="'+i+'">'+options.map((s,j)=>'<option value="'+j+'" '+(j===status?'selected':'')+'>'+s+'</option>').join('')+'</select></label>';
   }).join('')||'<p>No visits match this status.</p>';
   target.querySelectorAll('[data-track]').forEach(el=>el.onchange=()=>{states.set(selected[Number(el.dataset.track)].asset_id,Number(el.value));draw();});
 }
 $('trackingFilter').onchange=draw;
 $('trackingExport').disabled=!selected.length;
 $('trackingExport').onclick=()=>{
   const table=[['Scope','Transformer ID','Day','Crew','Visit','Session status'],...selected.map((a,i)=>[$('mode').textContent,a.asset_id,shifts[i].day,shifts[i].crew,shifts[i].visit,options[states.get(a.asset_id)||0]])];
   const href=URL.createObjectURL(new Blob(['\ufeff'+planCsv(table)],{type:'text/csv;charset=utf-8'}));const link=document.createElement('a');link.href=href;link.download='inspection-status-register.csv';link.click();setTimeout(()=>URL.revokeObjectURL(href),30000);
 };
 draw();
}

function gapCodes(a){return data.history_mode&&a.reason_codes?.length?a.reason_codes:['MISSING_READING'];}
function initGapFilters(){
 const select=$('gapFilter');
 const codes=[...new Set(unknown.flatMap(gapCodes))];
 select.replaceChildren(new Option('All evidence gaps',''),...codes.map(code=>new Option((gapLabels[code]||code)+' ('+unknown.filter(a=>gapCodes(a).includes(code)).length+')',code)));
 select.onchange=reset;$('resolutionFilter').onchange=reset;
}
function resolutionControls(a){
 return '<section class="resolution-controls"><h3>Evidence follow-up</h3><label>Review status <select id="resolutionStatus"><option value="0">Not started</option><option value="1">Evidence requested</option><option value="2">Evidence received · verify</option></select></label><p>Session-only workflow. Status does not change ranking or certify evidence. Update the authoritative dataset and regenerate the report after verification.</p></section>';
}
function bindResolution(a){
 const control=$('resolutionStatus');if(!control)return;
 control.value=String(reviewStates.get(a.asset_id)||0);
 control.onchange=()=>{reviewStates.set(a.asset_id,Number(control.value));if($('resolutionFilter').value)reset();};
}

function benchmarkExplorer(folds,labels){
 const target=$('benchmarkExplorer');if(!target)return;
 const eligible=folds.filter(f=>Object.keys(f.benchmark||{}).length);
 if(!eligible.length){target.textContent='No eligible benchmark window available.';return;}
 target.innerHTML='<div class="fields"><label>Historical window <select id="benchWindow">'+eligible.map((f,i)=>'<option value="'+i+'">'+esc(f.start)+' to '+esc(f.end)+'</option>').join('')+'</select></label><label>Inspection budget <select id="benchBudget">'+[5,10,20,50].map(k=>'<option '+(k===20?'selected':'')+'>'+k+'</option>').join('')+'</select></label><label>Metric <select id="benchMetric"><option value="ndcg">NDCG</option><option value="precision">Precision</option><option value="recall">Recall</option></select></label></div><div id="benchBars" aria-live="polite"></div><h3>Sensitivity explorer</h3><div id="sensitivityBars"></div>';
 const bar=(name,n)=>'<div class="model-bar"><span>'+esc(name)+'</span><progress aria-label="'+esc(name).replaceAll('"','&quot;')+'" max="1" value="'+Math.max(0,Math.min(1,n))+'"></progress><strong>'+(100*n).toFixed(1)+'%</strong></div>';
 function draw(){
  const fold=eligible[Number($('benchWindow').value)], k=Number($('benchBudget').value), metric=$('benchMetric').value;
  const values=Object.entries(fold.benchmark).map(([name,items])=>[labels[name]||name,items.find(m=>m.k===k)?.[metric]]).filter(x=>Number.isFinite(x[1])).sort((a,b)=>b[1]-a[1]);
  $('benchBars').innerHTML=values.map(x=>bar(...x)).join('')||'<p>No measurements for this selection.</p>';
  $('sensitivityBars').innerHTML=(data.sensitivity||[]).map(s=>[s.label,s.comparisons.find(m=>m.k===k)?.jaccard]).filter(x=>Number.isFinite(x[1])).map(x=>bar(...x)).join('')||'<p>No sensitivity measurements for this budget.</p>';
 }
 ['benchWindow','benchBudget','benchMetric'].forEach(id=>$(id).onchange=draw);draw();
}

function syncNavigation(title){
 const ids={'Operations command center':'commandCenter','Pilot economics':'business','Maintenance history':'historyView','Data quality audit':'qualityAudit','Model intelligence':'modelNavigation'};
 const active=ids[title]||(review?'missing':'queue');
 document.querySelectorAll('header nav button').forEach(b=>{
  const chosen=b.id===active;
  b.classList.toggle('nav-active',chosen);
  b.setAttribute('aria-pressed',String(chosen));
 });
}
