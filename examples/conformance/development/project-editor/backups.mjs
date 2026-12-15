// Checksums detect accidental changes to stored projects. They do not authenticate files.
function checksum(text){
 let value=0x811c9dc5;
 for(let i=0;i<text.length;i++)value=Math.imul(value^text.charCodeAt(i),16777619);
 return (value>>>0).toString(16).padStart(8,'0');
}

export function backups(store,parseProject){
 const previous=store+'.previous',manual=store+'.manual',rename=store+'.rename',damaged=store+'.damaged';
 let last=null,blocked=false;
 function pack({schema,files,active}){
  // Key order in imported JSON must not affect the integrity check.
  const project={schema,files:files.map(({name,source,mode})=>({name,source,mode})),active,version:2};
  return {...project,checksum:checksum(JSON.stringify(project))};
 }
 const encode=project=>JSON.stringify(pack(project));
 function load(raw,legacy=false){
  if(raw===null)return null;
  const p=JSON.parse(raw),files=parseProject(raw);
  const active=p.active??0;
  if(!Number.isInteger(active)||!files[active])throw Error('Invalid active file.');
  const project={schema:store,files,active};
  if(p.version===undefined&&p.checksum===undefined&&legacy)return project;
  if(p.version!==2||p.checksum!==pack(project).checksum)throw Error('Project checksum mismatch.');
  return project;
 }
 function startup(){
  let raw;
  try{raw=last=localStorage.getItem(store)}
  catch{blocked=true;return {message:'Browser storage is unavailable. Save a copy before leaving.'}}
  if(raw!==null){
   try{return {project:load(raw,true)}}catch{
    try{
     if(localStorage.getItem(damaged)===null)localStorage.setItem(damaged,raw);
     if(localStorage.getItem(damaged)!==raw)blocked=true;
    }catch{blocked=true}
   }
  }
  for(const slot of [previous,manual,rename]){
   try{
    const project=load(localStorage.getItem(slot));
    if(project)return {project,message:'Recovered a saved project. Review Backups before running.'};
   }catch{}
  }
  if(raw!==null){
   blocked=true;
   return {message:'Damaged project. Download the original in Backups. Save changes as a separate file.'};
  }
  return {};
 }
 function check(){
  if(blocked)throw Error('Automatic saves paused. Download a copy.');
  if(localStorage.getItem(store)!==last)throw Error('Project changed in another tab. Save a copy before reloading.');
 }
 function save(project){
  check();
  const next=encode(project);
  if(last===next)return;
  if(last!==null){
   let good;
   try{good=load(last,true)}catch{}
   if(good)localStorage.setItem(previous,encode(good));
  }
  localStorage.setItem(store,next);last=next;
 }
 function checkpoint(project,beforeRename=false){
  check();localStorage.setItem(beforeRename?rename:manual,encode(project));
 }
 function options(){
  return [manual,previous,rename].map((slot,i)=>{
   const title=['Project backup','Previous save','Before rename'][i];
   try{return {title,project:load(localStorage.getItem(slot))}}
   catch{return {title,invalid:true}}
  });
 }
 return {startup,save,checkpoint,options,original:()=>localStorage.getItem(damaged)??(blocked?last:null)};
}
