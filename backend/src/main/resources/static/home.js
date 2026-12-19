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

// Isometric tank with separate radiator banks, porcelain bushings and conservator.
const repeat=(n,fn)=>Array.from({length:n},(_,i)=>fn(i)).join('');
const bushing=(x,y,s)=>`<g transform="translate(${x} ${y}) scale(${s})">
<ellipse rx="17" ry="7" fill="#777196"/><path d="M-8 0v-72h16V0Q0 6-8 0" fill="#403964"/>
${repeat(5,i=>`<g transform="translate(0 ${-9-i*11})"><ellipse rx="15" ry="6" fill="#433759"/><path d="M-15 0l6-6q9-5 18 0l6 6Q0 8-15 0" fill="url(#china)"/></g>`)}
<ellipse cy="-68" rx="8" ry="4" fill="#e68a45"/><rect x="-4" y="-82" width="8" height="14" fill="#eb8b46"/><ellipse cy="-82" rx="4" ry="2" fill="#ffdb98"/></g>`;
byId('machine').innerHTML=`<defs>
<linearGradient id="china"><stop stop-color="#52446e"/><stop offset=".32" stop-color="#aca6c7"/><stop offset=".65" stop-color="#675783"/><stop offset="1" stop-color="#342d49"/></linearGradient>
<linearGradient id="metal" x2="0" y2="1"><stop stop-color="#b0a9cc"/><stop offset=".3" stop-color="#f6f5ff"/><stop offset=".7" stop-color="#a39abb"/><stop offset="1" stop-color="#696183"/></linearGradient>
<linearGradient id="front"><stop stop-color="#eceaf7"/><stop offset="1" stop-color="#b3accd"/></linearGradient>
<filter id="shade" x="-30%" width="160%" y="-50%" height="200%"><feGaussianBlur stdDeviation="12"/></filter></defs>
<path d="M55 358L310 476 555 357 305 247Z" fill="#71608d" opacity=".28" filter="url(#shade)"/>
<g fill="none" stroke="#bdb3d4" stroke-dasharray="5 5"><path d="M26 350L314 483 583 353 295 220Z"/><path d="M75 104V371M512 126V388"/></g>
<g stroke="#413858" stroke-width="1.5" stroke-linejoin="round">
${repeat(2,i=>`<g transform="translate(${145+147*i} ${364+67*i})"><path d="M0 0v14l26 12 195-91v-14L26 12Z" fill="#554974"/><path d="M0 0l26 12 195-91-26-12Z" fill="#9b91b9"/><path d="M0 0v14l26 12V12Z" fill="#c9c5df"/></g>`)}
<path d="M113 177L327 275V438L113 340Z" fill="url(#front)"/><path d="M327 275L487 201V364L327 438Z" fill="#766a99"/>
<g transform="matrix(1 .46 0 1 125 208)">
${repeat(17,i=>`<g transform="translate(${i*10} 0)"><path d="M0 0h5l-24 22v114h-5V22Z" fill="#655881"/><path d="M0 0h5l-24 22h-5Z" fill="#faf9ff"/><path d="M-24 22h5v114h-5Z" fill="#cfcbe6"/></g>`)}
<path d="M-27 73H143v6H-27Z" fill="#e6e2f6"/></g>
<g transform="matrix(1 -.46 0 1 347 285)">
${repeat(7,i=>`<g transform="translate(${i*11+59} 0)"><path d="M0 0h5l21 19v112h-5L0 112Z" fill="#544970"/><path d="M0 0h5l21 19h-5Z" fill="#e0d9ed"/><path d="M21 19h5v112h-5Z" fill="#aea5cb"/></g>`)}
<rect width="48" height="63" rx="3" fill="#f6f5f9"/><rect x="5" y="6" width="38" height="10" fill="#534570"/>${repeat(6,i=>`<path d="M6 ${23+i*6}h36M19 ${23+i*6}v6" stroke-width="1"/>`)}
<path d="M24 76L6 108H42Z" fill="#ffbf59"/><path d="M27 84l-9 12h6l-3 9 10-13h-7Z" fill="#423457" stroke="none"/></g>
<path d="M96 165v11l231 106 176-81v-11Z" fill="#6c608b"/><path d="M96 165L272 84 503 190 327 271Z" fill="#e8e6f4"/>
<path d="M119 165L272 95 480 190 327 260Z" fill="#c5bedc"/>
${repeat(10,i=>`<ellipse cx="${112+i*22}" cy="${166+i*10.1}" rx="3.4" ry="2" fill="#827696"/>`)}
${repeat(7,i=>`<ellipse cx="${349+i*22}" cy="${255-i*10.1}" rx="3.4" ry="2" fill="#827696"/>`)}
<path d="M302 129v-50M432 186v-62" stroke-width="14"/><path d="M302 129v-50M432 186v-62" stroke="#9990b7" stroke-width="10"/>
<g transform="translate(298 66) skewY(24)"><path d="M0-35H158C195-35 195 35 158 35H0Z" fill="url(#metal)"/><ellipse rx="29" ry="35" fill="#e4def1"/><ellipse rx="22" ry="28" fill="#afa7cc"/>
<path d="M-5 16v-33h10v33Z" fill="#fff"/><path d="M-4 15V-5h8v20Z" fill="#ee7b38" stroke="none"/>
${[28,139].map(x=>`<path d="M${x} -35c38 0 38 70 0 70h8c38 0 38-70 0-70Z" fill="#675c83"/>`).join('')}</g>
${repeat(3,i=>bushing(198+i*61,154+i*28,1.05))}
${repeat(4,i=>bushing(160+i*48,174+i*22,.62))}
<path d="M481 166v31l-24 11" fill="none" stroke-width="9"/><path d="M481 166v31l-24 11" fill="none" stroke="#e98245" stroke-width="6"/>
</g>
<g stroke="#7349b4" fill="none" stroke-width="1.2"><path d="M200 114H125L87 76H23M204 316H70L25 271M456 156H529L563 122"/></g>
${[[200,114],[204,316],[456,156]].map(([x,y])=>`<circle cx="${x}" cy="${y}" r="9" fill="#ec7840" opacity=".28"/><circle cx="${x}" cy="${y}" r="5" fill="#de6229" stroke="white" stroke-width="2"/>`).join('')}
<g fill="#574b70" font-size="13" font-family="monospace"><text x="22" y="65">Bushings</text><text x="9" y="242">Cooling<tspan x="9" dy="15">fins</tspan></text><text x="570" y="112" text-anchor="end">Conservator</text></g>`;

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
