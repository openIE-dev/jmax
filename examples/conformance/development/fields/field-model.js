// First-axis-fastest coordinates are the same in the kernel, table and camera file.
export const clamp=(v,lo,hi)=>Math.min(hi,Math.max(lo,v));
export const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const unit=s=>s==='1'?'':s||'';
const indices=n=>Array.from({length:n},(_,i)=>i);
export function fieldModel({spec={},data,shape,units=[]}){
 const volume=shape?.length===3;
 if(!shape||!shape.every(n=>Number.isInteger(n)&&n>=2))throw Error('Run the grid again to generate the field shape.');
 const [nx,ny,nz=1]=shape, count=nx*ny*nz;
 const axes=volume?data.slice(0,3):data.length===1?[indices(nx),indices(ny),[0]]:[data[0],data[1],[0]];
 const values=volume?data[3]:Array.from({length:count},(_,i)=>data.at(-1)[i%nx][Math.floor(i/nx)]);
 const vectors=volume&&data.length===7?data.slice(4):null;
 if(![values,...vectors||[]].every(a=>a.length===count&&a.every(Number.isFinite)))throw Error('Invalid field values.');
 const coords=axes.map((a,j)=>{
  if(a.length!==[nx,ny,nz][j]||!a.every((x,i)=>Number.isFinite(x)&&(!i||x>a[i-1])))throw Error('Invalid axis.');
  return a.at(-1)-a[0]
 });
 let lo=Infinity,hi=-Infinity,speed=0;
 for(let i=0;i<count;i++){
  lo=Math.min(lo,values[i]);hi=Math.max(hi,values[i]);
  if(vectors)speed=Math.max(speed,Math.hypot(vectors[0][i],vectors[1][i],vectors[2][i]))
 }
 if(![...coords,hi-lo,speed].every(Number.isFinite))throw Error('Rescale this field to fit the display range.');
 const extent=Math.max(...coords);
 const normalized=axes.map((a,j)=>a.map(x=>((x-a[0])-coords[j]/2)/extent));
 const at=([i,j,k])=>i+nx*(j+ny*k);
 const index=id=>[id%nx,Math.floor(id/nx)%ny,Math.floor(id/(nx*ny))];
 const pos=ijk=>ijk.map((i,j)=>normalized[j][i]);
 const level=t=>hi>lo?(t-lo)/(hi-lo):.5;
 const unitsForAxis=data.length===1?['','','']:units.slice(0,3).map(unit);
 const labels=[spec.xlabel||'X',spec.ylabel||'Y','Z'];
 const valueUnit=unit(units[volume?3:data.length-1]),vectorUnit=unit(units[4]);
 const title=spec.title||'Scalar field';
 const modes=volume?['Volume','Slice','Surface',...vectors?['Vectors']:[]]:['Surface'];
 // This checksum binds a view to its data. It is not a security credential.
 let hash=2166136261;
 for(const s of [JSON.stringify([shape,units,title,labels]),...data.map(a=>JSON.stringify(a))]){
  for(let i=0;i<s.length;i++)hash=Math.imul(hash^s.charCodeAt(i),16777619)
 }
 const grid=(hash>>>0).toString(16).padStart(8,'0');
 const initial=()=>({schema:'jmax.field.v1',grid,mode:modes[0],axis:2,selection:axes.map(a=>Math.floor(a.length/2)),
  clip:axes.map(a=>[0,a.length-1]),yaw:32,pitch:28,zoom:1,pan:[0,0]});
 function restore(input){
  const s=initial();
  const valid=(x,a,b)=>Number.isFinite(x)&&x>=a&&x<=b;
  const triple=a=>Array.isArray(a)&&a.length===3;
  if(!input||input.grid!==grid||input.schema!==s.schema||!modes.includes(input.mode)||
    ![0,1,2].includes(input.axis)||(!volume&&input.axis!==2)||
    !valid(input.yaw,-180,180)||!valid(input.pitch,-90,90)||!valid(input.zoom,.5,3)||
    !Array.isArray(input.pan)||input.pan.length!==2||!input.pan.every(v=>valid(v,-1,1))||
    !triple(input.selection)||!triple(input.clip)||!input.clip.every((c,j)=>Array.isArray(c)&&c.length===2&&
     c.every(Number.isInteger)&&c[0]>=0&&c[1]<axes[j].length&&c[0]<=c[1]&&
     Number.isInteger(input.selection[j])&&valid(input.selection[j],...c)))
   throw Error('This view does not match the grid or contains invalid controls.');
  for(const k of Object.keys(s))s[k]=input[k];
  return s
 }
 return {volume,axes,normalized,values,vectors,nx,ny,nz,at,index,pos,level,lo,hi,speed,
  labels,unitsForAxis,valueUnit,vectorUnit,title,modes,initial,restore}
}
export function camera(s,w,h){
 const az=s.yaw*Math.PI/180,el=s.pitch*Math.PI/180;
 const a=Math.cos(az),b=Math.sin(az),c=Math.cos(el),d=Math.sin(el);
 const right=[a,b,0],up=[-b*d,a*d,c],eye=[b*c,-a*c,d];
 const scale=Math.min(w*.69,h*.77)*s.zoom,cx=w*(.5+s.pan[0]),cy=h*(.5+s.pan[1]);
 const project=p=>[cx+dot(p,right)*scale,cy-dot(p,up)*scale,dot(p,eye)];
 return {project,right,up,eye,scale,cx,cy}
}
const palette=[[54,57,132],[53,119,192],[42,193,183],[184,226,134],[255,181,83],[252,100,81]];
export function rgb(t){
 const x=clamp(t,0,1)*(palette.length-1),i=Math.min(palette.length-2,Math.floor(x));
 return palette[i].map((a,k)=>Math.round(a+(palette[i+1][k]-a)*(x-i)))
}
export const color=t=>'rgb('+rgb(t).join(',')+')';
