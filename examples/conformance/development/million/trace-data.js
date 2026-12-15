// Inclusive source offsets, even when the horizontal coordinates repeat or turn back.
export function traceData({data,spec={},units=[]},variables=[]){
 if(!data?.length||!data.every(a=>Array.isArray(a)&&a.length&&a.length===data[0].length&&a.every(Number.isFinite)))
  throw Error('Use finite, nonempty vectors of equal length.');
 const n=data[0].length, explicit=data.length>1, x=i=>explicit?data[0][i]:i;
 const ys=explicit?data.slice(1):data;
 const label=(name,u)=>u&&u!=='1'&&!name.endsWith(' ('+u+')')?name+' ('+u+')':name;
 const xl=label(spec.xlabel||(explicit?'X':'Sample'),explicit?units?.[0]:null);
 const names=ys.map((y,j)=>{
  const v=variables.find(v=>v.numeric?.length===n&&y.every((a,i)=>a===v.numeric[i]));
  return label(ys.length===1?spec.ylabel||v?.name||'Value':v?.name||'Series '+(j+1),units?.[j+Number(explicit)])
 });
 const yl=names.length===1?names[0]:spec.ylabel||'Value';
 const title=spec.title||'Line chart';
 const columns=explicit?[data[0],...ys]:ys;
 function window(first,last,pixels){
  // Keep first, last and both extrema for each column of each contiguous
  // bucket. Sorting source indices preserves the order of vertical segments.
  const step=Math.max(1,Math.ceil((last-first+1)/Math.max(1,Math.floor(pixels))));
  const points=[],minimum=columns.map(()=>first),maximum=minimum.slice();
  for(let i=first;i<=last;i+=step){
   const end=Math.min(i+step-1,last);
   if(step===1)points.push(i);
   const keep=step===1?null:new Set([i,end]);
   for(let j=0;j<columns.length;j++){
    const a=columns[j];
    let low=i,high=i;
    for(let k=i+1;k<=end;k++){
     if(a[k]<a[low])low=k;
     if(a[k]>a[high])high=k
    }
    if(a[low]<a[minimum[j]])minimum[j]=low;
    if(a[high]>a[maximum[j]])maximum[j]=high;
    if(keep){keep.add(low);keep.add(high)}
   }
   if(keep)points.push(...Array.from(keep).sort((a,b)=>a-b))
  }
  const left=explicit?x(minimum.shift()):first,right=explicit?x(maximum.shift()):last;
  const bottom=Math.min(...ys.map((y,j)=>y[minimum[j]])),top=Math.max(...ys.map((y,j)=>y[maximum[j]]));
  return {points,minimum,maximum,left,right,bottom,top}
 }
 return {n,x,ys,xl,yl,title,explicit,names,window}
}
