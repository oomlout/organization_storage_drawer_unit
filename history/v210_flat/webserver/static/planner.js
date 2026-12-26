const $ = id => document.getElementById(id);
const {defaults, designs} = JSON.parse($('data').textContent);
const form = $('controls'), fields = form.elements;
let latest, serial=0, zoom=1, offset=[0,0], dragging, busy=false;
function load(d) {
  for(const k in defaults) fields[k].value=d[k];
  refresh();
}
function settings(){
  return Object.fromEntries(Object.entries(defaults).map(([k,v])=>[k,typeof v==='number'?Number(fields[k].value):fields[k].value]));
}
function menu(){
  $('saved').length=1;
  designs.forEach(s=>$('saved').add(new Option(s.settings.name,s.id)));
}
function links(s){
  $('files').replaceChildren();
  for(const file of s.files){
    const a=document.createElement('a');
    a.href='/planner/files/'+s.id+'/'+file; a.textContent=file;
    $('files').append(a);
  }
}
$('saved').onchange=async()=>{
  const s=designs.find(s=>s.id===$('saved').value);
  if(s){load(s.settings); links(s)}
};
const fmt = n => +n.toFixed(3);
const size = v => v.map(fmt).join(' × ');
function draw(){
  if(!latest)return;
  const {plan:p,outline,openings}=latest, {W,H}=p;
  const view=document.querySelector('[name=view]:checked').value;
  const wrap=view==='wrap',full=view==='assembly';
  $('key').dataset.view=view;
  const w=wrap?W:full?p.outer[0]:p.face[0],h=wrap?H:full?p.outer[1]:p.face[1];
  const left=(W-w)/2,top=(H-h)/2;
  const scale=Math.max(...(wrap?p.outer:[w,h]))/370, pad=scale*35;
  const vw=((wrap?p.outer[0]:w)+2*pad)/zoom,vh=((wrap?p.outer[1]:h)+2*pad)/zoom;
  $('drawing').setAttribute('viewBox',[W/2-vw/2+offset[0],H/2-vh/2+offset[1],vw,vh].join(' '));
  let html='';
  function rect(x,y,w,h,color,stroke='#214445',r=0){
    html+='<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" rx="'+r+'" fill="'+color+'" stroke="'+stroke+'" stroke-width=".42"/>';
  }
  if(full) for(const v of p.boards)rect(v.x,v.y,v.w,v.h,'#e3bd88','#9b7347');
  if(!wrap)html+='<path d="'+outline+openings+'" fill-rule="evenodd" fill="#00b1b7" stroke="#116469" stroke-width=".43"/>';
  if(wrap){
    for(const [i,v] of p.boards.entries()){
      rect(v.x,v.y,v.w,v.h,i%2?'#efcf9b':'#e1b67a','#895927');
    }
    const factor=Math.min((w-60)/190,(h-70)/50);
    html+='<g transform="translate('+W/2+' '+H/2+') scale('+factor+')" text-anchor="middle" fill="#183a3a"><text y="-14" font-size="10" font-weight="600">&#8635; Clockwise spiral</text><text y="2" font-size="8">Top &amp; bottom · '+p.boards[0].length+' mm</text><text y="15" font-size="8">Left &amp; right · '+p.boards[1].length+' mm</text></g>';
  }
  if(!wrap)for(const v of p.mounts)rect(v.x-p.hole/2,v.y-p.hole/2,p.hole,p.hole,v.screw?'#fec601':'#fff');
  if(full||wrap)html+=latest.hardware;
  function dimension(x,y,length,angle){
    const n=length/scale;
    html+='<g transform="translate('+x+' '+y+') rotate('+angle+') scale('+scale+')"><path d="M0 -4v8m0 -4h'+n+'m0 -4v8" stroke="#486363" stroke-width=".7"/><rect x="'+(n/2-34)+'" y="-8" width="68" height="16" fill="#f8faf9"/><text x="'+n/2+'" y="3.8" font-size="10.5" font-weight="600" text-anchor="middle" fill="#193838">'+fmt(length)+' mm</text></g>';
  }
  if(full||wrap)html+=latest.dimensions;
  else {
    dimension(left,top-15*scale,w,0);
    dimension(left-15*scale,top+h,h,-90);
  }
  $('drawing').innerHTML=html;
  $('title').textContent=p.settings.columns+' × '+p.settings.rows+' per face';
  $('sub').textContent=(wrap?'Timber · ':full?'Overall · ':'Face · ')+size([w,h])+' mm';
  $('size').textContent=p.bin_spec.across+' mm across × '+p.bin_spec.depth+' deep × '+p.bin_spec.height+' high';
  $('bins').textContent=p.count+' · '+fmt(p.count*p.bin_spec.capacity_ml/1000)+' L';
  $('plate').textContent=size(p.face);
  $('clearance').textContent=fmt(p.settings.clearance);
  $('side').textContent=fmt(p.margins.side);
  $('end').textContent=fmt(p.margins.end);
  $('column-gap').textContent=p.column_gap===null?'—':fmt(p.column_gap);
  const gaps=[...new Set(p.row_gaps.map(fmt))];
  $('gap').textContent=gaps.length?gaps.join(' / '):'—';
  $('gap').title=gaps.length>1?'End pairs / middle rows':'';
  $('inset').textContent=fmt(p.inset);
  $('caps').textContent=p.cap_insets.top+' / '+p.cap_insets.bottom;
  const lengths=p.boards.map(b=>b.length);
  $('cut').textContent=lengths[0]===lengths[1]?'4 × '+lengths[0]:'2 × '+lengths[0]+' + 2 × '+lengths[1];
  $('note').className='';
  if(!latest.beams){
    $('beam-guide').hidden=true;
    $('note').textContent='Restart the planner to load the new joiner beam sizes.';
    return;
  }
  const {joiner,shared,standard_snap,standard_screw,wide_screw}=latest.beams;
  $('beam-guide').hidden=false;
  $('beam-size').textContent=joiner
    ? shared+' × '+joiner.gap_mm+' mm gap joiner beam · '+joiner.runner_mm+' mm runner'
    : (p.column_gap===null?'Single column · no joiner beam':'Separate runners · no joiner beam');
  const counts=[];
  if(joiner)counts.push(fmt(p.column_gap)+' mm actual gap');
  if(standard_snap)counts.push(standard_snap+' standard snap');
  if(standard_screw)counts.push(standard_screw+' standard screw');
  if(wide_screw)counts.push(wide_screw+' wide screw');
  $('beam-counts').textContent=counts.join(' · ');
  $('beam-download').hidden=!joiner;
  if(joiner)$('beam-download').href='/planner/beams/'+joiner.gap_mm+'.stl';
  else $('beam-download').removeAttribute('href');
  const brackets=p.plates.length+' V9 brackets and '+p.corners.length+' L corners per face. ';
  $('note').textContent=wrap?brackets+'White circles show M6 centres. Check crossing screws before drilling.':
    (full?brackets:'')+p.mounts.length+' beams total for both faces. Boards are '+p.depth+' mm deep.';
}
async function post(path,data=settings()){
  const r=await fetch('/planner/'+path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});
  const response=await r.json();
  if(!r.ok)throw Error(response.error||'Check the server log.');
  return response;
}
function error(e){$('note').className='bad';$('note').textContent=e.message}
async function refresh(fill=false){
  const n=++serial;
  $('beam-guide').hidden=true;
  $('files').replaceChildren();
  $('save').disabled=true;
  $('fit-status').className='';
  fields.height.readOnly=fields.shape.value==='square';
  if(fields.height.readOnly)fields.height.value=fields.width.value;
  $('fit-status').textContent=fields.height.readOnly?'Square face. Height follows width.':'Enter the exact laser-cut face size.';
  try{
    const input=settings();
    if(fill)input.mode='fill';
    const next=await post('preview',input);
    if(n!==serial)return;
    latest=next;
    const p=next.plan;
    if(fill){
      for(const key of ['columns','rows'])fields[key].value=p.settings[key];
      $('fit-status').textContent='Fitted '+p.settings.columns+' × '+p.settings.rows+'. You can edit the grid below.';
    }
    fit();$('save').disabled=busy;
  }catch(e){
    if(n!==serial)return;
    latest=null;
    $('drawing').replaceChildren();
    for(const k of ['bins','plate','cut','title','sub','size','clearance','side','end','gap','column-gap','inset','caps'])$(k).textContent='—';
    $('fit-status').className='bad';
    $('fit-status').textContent=e.message;
    error(e);
  }
}
form.oninput=e=>{if(e.target.name!=='name')refresh();else $('files').replaceChildren();$('saved').value=''};
$('fill').onclick=()=>{$('saved').value='';refresh(true)};
form.onsubmit=async e=>{
  e.preventDefault(); if(!latest||busy)return;
  busy=true;form.inert=true;$('saved').disabled=true;$('save').textContent='Building…';
  try{
    const s=await post('save');
    const previous=designs.find(v=>v.id===s.id);
    if(previous)Object.assign(previous,s);else designs.push(s);
    menu();$('saved').value=s.id;
    $('note').className='';$('note').textContent='Built '+s.id;links(s);
  }catch(e){error(e)}
  finally{busy=false;form.inert=false;$('saved').disabled=false;$('save').textContent='Save & build files ↗'}
};
function fit(){zoom=1;offset=[0,0];draw()}
$('fit').onclick=fit;$('plus').onclick=()=>{zoom=Math.min(12,zoom*1.5);draw()};
$('minus').onclick=()=>{zoom=Math.max(.5,zoom/1.5);draw()};
document.querySelectorAll('[name=view]').forEach(el=>el.onchange=fit);
const svg=$('drawing');
svg.onpointerdown=e=>{svg.setPointerCapture(e.pointerId);dragging=[e.clientX,e.clientY]};
svg.onpointermove=e=>{if(!dragging)return;const s=svg.getScreenCTM().a;
  offset[0]-=(e.clientX-dragging[0])/s;offset[1]-=(e.clientY-dragging[1])/s;
  dragging=[e.clientX,e.clientY];draw()};
svg.onlostpointercapture=()=>dragging=null;
menu();load(defaults);
