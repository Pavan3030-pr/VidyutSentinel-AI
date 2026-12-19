const byId=id=>document.getElementById(id);
function capacity(){
  const crews=byId('crews').value, visits=byId('visits').value;
  byId('build').href='planner.html?crews='+crews+'&visits='+visits;
  byId('nc').value=crews;
  byId('nv').value=visits;
  byId('total').textContent=crews*visits+(crews*visits===1?' visit':' visits');
}
document.querySelector('.capacityBox').oninput=capacity;
window.addEventListener('pageshow',capacity);
capacity();

async function fleetPreview(){
 const target=byId('preview-content'), link=byId('preview-link'), tabs=[...document.querySelectorAll('[data-preview]')];
 if(!target)return;
 let fleet;
 function render(view){
   tabs.forEach(t=>t.setAttribute('aria-pressed',String(t.dataset.preview===view)));
   link.href=view==='review'?'planner.html?view=missing':'planner.html';
   if(!fleet)return;
   const candidates=fleet.filter(a=>view==='review'?a.hybrid_score==null:Number.isFinite(a.hybrid_score));
   target.replaceChildren();
   const count=document.createElement('p');count.className='preview-count';count.textContent=candidates.length+' '+(view==='review'?'awaiting evidence':'scored candidates');target.append(count);
   const list=document.createElement('ol');list.className='preview-list';
   for(const a of candidates.slice(0,4)){const li=document.createElement('li'),name=document.createElement('strong'),value=document.createElement('span');name.textContent=a.asset_id;value.textContent=view==='review'?'Evidence required':a.hybrid_score.toFixed(1)+' priority points';li.append(name,value);list.append(li);}
   target.append(list);
 }
 tabs.forEach(t=>t.onclick=()=>render(t.dataset.preview));
 try{
   const response=await fetch('/api/v1/transformers',{signal:AbortSignal.timeout(8000)});
   if(!response.ok)throw Error('Unavailable');
   const payload=await response.json();
   fleet=Array.isArray(payload)?payload:payload.ranking||payload.transformers||payload.candidates||payload.rows;
   if(!Array.isArray(fleet))throw Error('Unexpected response');
   render(tabs.find(t=>t.getAttribute('aria-pressed')==='true').dataset.preview);
 }catch{target.textContent='Live preview unavailable. Open the planner to retry.';}
}
fleetPreview();
