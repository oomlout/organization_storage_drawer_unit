"use strict";
const el = id => document.getElementById(id);
const {defaults, designs} = JSON.parse(el('data').textContent);
const views = {studio:'studio.jpg', exploded:'exploded.jpg', cuts:'cuts.svg'};
const primary = {'assembly.html':'Download offline guide (HTML)','assembly.pdf':'Full assembly guide (PDF)','cut-list.pdf':'Cut list (PDF)','cuts.csv':'Cut list (CSV)','contact-sheet.jpg':'Contact sheet',
  'cut-sheet.pdf':'Cut sheet','cuts.dxf':'DXF','drilling.csv':'Drill map',
  'print-list.pdf':'Print list','assembly.blend':'Blender scene','booklet-pages.jpg':'Booklet preview'};
const api = '/planner/modular/';
let version = 0, current, svg, active = 'layout', timer;
function note(text='', error=false) {
  el('message').textContent = text;
  el('message').classList.toggle('error',error);
}
function field(tag,text) {
  const node=document.createElement(tag);
  node.textContent=text;
  return node;
}
function row(id,key,value) {
  const div=field('div', key);
  div.className='row';
  div.append(field('b',value));
  el(id).append(div);
}
async function request(url,data) {
  const res=await fetch(api+url,data ? {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)} : {});
  const obj=await res.json();
  if (!res.ok) throw Error(obj.error || 'Could not open the setup.');
  return obj;
}
function url(path) {
  return api+'files/'+current.id+'/'+path.split('/').map(encodeURIComponent).join('/');
}
function show(view) {
  const available=v=>v==='layout' || current?.files?.includes(views[v]);
  active=available(view)?view:'layout';
  document.querySelectorAll('[data-view]').forEach(b=>{
    b.disabled=!available(b.dataset.view);
    b.classList.toggle('selected',active===b.dataset.view);
    b.title=b.disabled?'Build the setup to open this view':'';
  });
  el('legend').hidden=active!=='layout';
  if (active==='layout') el('visual').innerHTML=svg;
  else {
    const img=new Image();
    img.src=url(views[active]);
    img.alt=active+' · '+current.settings.name;
    el('visual').replaceChildren(img);
  }
}
function library(design) {
  current=design;
  el('library').hidden=!design?.files?.length;
  el('primary').replaceChildren();
  el('links').replaceChildren();
  show(active);
  if (el('library').hidden) return;
  el('filecount').textContent=design.files.length+' files';
  for(const path of new Set([...Object.keys(primary),...design.files])){
    if(!design.files.includes(path)) continue;
    const a=field('a',primary[path]||path);
    a.href=url(path);
    a.target='_blank';
    el(primary[path]?'primary':'links').append(a);
  }
}
function display(p) {
  for(const [k,v] of [['Both faces',p.count+' pots'],['Capacity',p.capacity_ml/1000+' L'],
       ['Wrap · W × H',p.width+' × '+p.height+' mm'],['Depth',p.depth+' mm']]){
    const cell=field('div','');
    cell.append(field('small',k),field('strong',v));
    el('stats').append(cell);
  }
  for (const board of p.boards) row('cuts',board.side[0].toUpperCase()+board.side.slice(1),board.length+' × '+board.depth);
  el('trim').textContent='Fit the sides between the full-width top and bottom. Trim both tabs flush on the '+p.trim.panels+' top-row panels across both faces. Keep every lower tab.';
  for (const [k,v] of Object.entries(p.bom)) row('bom',k.replace(/^edge_(\d+)$/,'$1-seat edge').replaceAll('_',' '),v);
}
function choose(design) {
  if(!designs.some(s=>s.id===design.id)) designs.push(design);
  if(!Array.from(el('saved').options).some(o=>o.value===design.id))
    el('saved').add(new Option(design.settings.name,design.id));
}
async function track(id,token) {
  try {
    const s=await request('status/'+id);
    if(token!==version) return;
    el('build').disabled=s.state==='building';
    if(s.state==='building'){
      note(s.message||'Building files…');
      timer=setTimeout(()=>track(id,token),2500);
    }else{
      library(s);
      note(s.state==='ready'?'Files ready below ↓':s.message||'Saved. Build to create files.',s.state==='error');
    }
  }catch(e){if(token===version){note(e.message,true);el('build').disabled=false;}}
}
function form() {return Object.fromEntries(new FormData(el('builder')));}
async function preview() {
  clearTimeout(timer);
  const token=++version;
  el('saved').value='';
  el('build').disabled=true;
  el('zoom').disabled=true;
  if (!el('trim')) {
    note('Restart the local planner and reload this page to use the compact plywood cuts.',true);
    return;
  }
  el('hint').textContent=el('bin').value==='209'?'Use an even height. Each panel holds two 209 pots.':'Enter drawer counts for one face.';
  for (const id of ['stats','bom','cuts','trim']) el(id).replaceChildren();
  note();
  svg='';
  library(null);
  try {
    const result=await request('preview',form());
    if(token!==version)return;
    if(!result.plan.trim) throw Error('Restart the local planner before using these cut sizes.');
    svg=result.svg;
    display(result.plan);
    show('layout');
    el('zoom').disabled=false;
    const d=result.plan.settings;
    const s=designs.find(s=>Object.keys(d).every(k=>d[k]===s.settings[k]));
    if(s){
      el('saved').value=s.id;
      await track(s.id,token);
    }else el('build').disabled=false;
  } catch(e){if(token===version)note(e.message,true);}
}
function openSetup(d){
  for(const [key,v] of Object.entries(d))el(key).value=v;
  preview();
}
el('builder').oninput=preview;
el('builder').onsubmit=async e=>{
  e.preventDefault();
  const token=++version;
  el('build').disabled=true;
  note('Saving setup…');
  try{
    const s=await request('save',form());
    choose(s);
    if(token!==version)return;
    el('saved').value=s.id;
    library(null);
    await track(s.id,token);
  }catch(e){if(token===version){el('build').disabled=false;note(e.message,true);}}
};
el('saved').onchange=e=>openSetup(designs.find(d=>d.id===e.target.value)?.settings||{...defaults,name:''});
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>show(b.dataset.view));
el('zoom').onclick=()=>{
  el('large').replaceChildren(el('visual').firstElementChild.cloneNode(true));
  el('modal').showModal();
};
el('close').onclick=()=>el('modal').close();
designs.forEach(choose);
openSetup(defaults);
