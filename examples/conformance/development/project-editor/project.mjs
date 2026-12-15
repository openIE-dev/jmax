// Studio modules are project files. Includes never consult the network or a filesystem.
export const usesLinks=source=>/\binclude\b/.test(source);

function target(name,path){
 const parts=name.split('/').slice(0,-1).concat(path.split('/'));
 if(parts.some(p=>!p||p==='.'||p==='..'||/[\\:\u0000-\u001f]/.test(p)))return null;
 return parts.join('/');
}

export function decode({name,source},index){
 const lines=source.split('\n'),symbols=[],issues=[],links=[];
 const tokens=index.tokens.map(([kind,from,to,line,col,depth])=>({
  kind,from,to,line,col,depth,name,text:source.slice(from,to)
 }));
 if(index.error)issues.push({...index.error,name});
 for(let i=0;i<tokens.length;i++){
  const t=tokens[i],next=tokens[i+1],arg=tokens[i+2],end=tokens[i+3];
  if(!t.depth&&t.text==='include'&&next?.text==='('&&tokens[i-1]?.line!==t.line){
   const path=arg?.kind==='str'&&end?.text===')'&&end.line===t.line&&tokens[i+4]?.line!==t.line
     &&target(name,arg.text.slice(1,-1));
   if(path)links.push({...t,path});
   else issues.push({...t,message:'Use include("folder/file.jm") on its own line with a relative project path.'});
  }
  if(t.depth||t.text!=='fn'||next?.kind!=='id')continue;
  let first=t.line-2;
  while(first>=0&&/^\s*#/.test(lines[first]))first--;
  const help=lines.slice(first+1,t.line-1).map(s=>s.replace(/^\s*#\s?/,'')).join('\n');
  const signature=lines[t.line-1].trim().replace(/:\s*(#.*)?$/,'');
  symbols.push({...next,signature,help});
 }
 return {name,source,lines,tokens,issues,symbols,links,declarations:index.declarations};
}

export async function link(files,entry,read){
 const byName=new Map(files.map(f=>[f.name,f]));
 const seen=new Set(),pending=new Set(),modules=[],issues=[],symbols=[];
 const owner=new Map();
 let length=0;
 async function visit(file){
  if(seen.has(file.name))return;
  length+=file.source.length;
  if(length>1500000)throw Error('Combined script exceeds 1.5 million characters.');
  pending.add(file.name);
  const mod=await read(file);
  issues.push(...mod.issues);
  if(file!==entry&&!mod.declarations&&!mod.issues.length)
   issues.push({name:file.name,line:1,col:1,message:'Included files may only contain declarations and project includes.'});
  for(const edge of mod.links){
   const other=byName.get(edge.path);
   if(!other||other.mode!=='code')issues.push({...edge,message:'Missing JMax file '+edge.path});
   else if(pending.has(edge.path))issues.push({...edge,message:'Include cycle through '+edge.path});
   else await visit(other);
  }
  for(const s of mod.symbols){
   if(owner.has(s.text)&&owner.get(s.text)!==s.name)
    issues.push({...s,message:s.text+' is also defined in '+owner.get(s.text)});
   owner.set(s.text,s.name);
   symbols.push(s);
  }
  pending.delete(file.name);seen.add(file.name);modules.push(mod);
 }
 await visit(entry);
 const lines=[],locations=[];
 for(const m of modules){
  const skip=new Set(m.links.map(e=>e.line));
  m.lines.forEach((line,i)=>{
   lines.push(skip.has(i+1)?'':line);
   locations.push({name:m.name,line:i+1});
  });
 }
 return {modules,symbols,issues,source:lines.join('\n'),locations};
}

export function location(t){return t.name+':'+t.line+':'+t.col}

export function remap(message,locations){
 return message.replace(/\bat (\d+):(\d+)/g,(text,n,col)=>{
  const loc=locations[n-1];
  return loc?'at '+location({...loc,col}):text;
 });
}

// Rewrite only unqualified references. Ambiguous bindings abort the transaction.
export async function renameProject(files,definition,name,read){
 if(!name||name===definition.text||/[\r\n]/.test(name))throw Error('Choose a different function name.');
 const sample=await read({name:'',source:'let '+name+' = 1'});
 if(sample.issues.length||sample.tokens.length!==4||sample.tokens[1].kind!=='id'||sample.tokens[1].text!==name)
  throw Error('Enter one JMax identifier.');
 const code=files.filter(f=>f.mode==='code'),affected=new Set([definition.name]),mods=[];
 for(const file of code){
  if(file.name===definition.name||usesLinks(file.source))mods.push(await read(file));
 }
 for(let n=0;n<mods.length;n++){
  const count=affected.size;
  for(const m of mods)if(m.links.some(e=>affected.has(e.path)))affected.add(m.name);
  if(count===affected.size)break;
 }
 const changes=new Map();
 let count=0;
 for(const m of mods){
  if(!affected.has(m.name))continue;
  const graph=await link(code,m,read);
  if(graph.issues.length||graph.symbols.filter(s=>s.text===definition.text).length!==1)
   throw Error('Resolve ambiguous definitions or errors in '+m.name+' first.');
  if(graph.modules.some(mod=>mod.tokens.some(t=>t.kind==='id'&&t.text===name)))
   throw Error(name+' already occurs in '+m.name+' or its imports.');
  const refs=m.tokens.filter((t,i)=>{
   if(t.kind!=='id'||t.text!==definition.text||m.tokens[i-1]?.text==='.')return false;
   if(m.name===definition.name&&t.from===definition.from)return true;
   if(m.tokens[i+1]?.text!=='('||['fn','struct','type'].includes(m.tokens[i-1]?.text))
    throw Error('Cannot disambiguate '+definition.text+' at '+location(t)+'. No files changed.');
   return true;
  });
  if(!refs.length)continue;
  let source=m.source;
  for(const t of refs.reverse())source=source.slice(0,t.from)+name+source.slice(t.to);
  if(source.length>1500000||(await read({name:m.name,source})).issues.length)
   throw Error('Rename would invalidate '+m.name+'.');
  changes.set(m.name,source);
  count+=refs.length;
 }
 return {changes,count};
}
