// JMax wasm-bindgen builds have one local memory, initially 19 pages.
// Narrow its declaration before instantiation. Never edit instruction bytes.
// Reject a changed layout for review instead of silently losing the ceiling.
export function boundedModule(buffer){
 const src=new Uint8Array(buffer);
 if(new DataView(buffer).getUint32(0,true)!==0x6d736100)throw Error('Invalid JMax module');
 let offset=8;
 while(offset<src.length){
  const tag=src[offset++];
  let size=0,shift=0;
  for(;;){
   if(offset>=src.length||shift>28)throw Error('Invalid section length');
   const byte=src[offset++];
   size+=(byte&127)*2**shift;
   if(byte<128)break;
   shift+=7;
  }
  if(offset+size>src.length)throw Error('Incomplete JMax module');
  if(tag===5){
   if(size!==3||src[offset-1]!==3||src[offset]!==1||src[offset+1]!==0||src[offset+2]!==19)
    throw Error('Unsupported JMax memory declaration');
   const out=new Uint8Array(src.length+2);
   out.set(src.subarray(0,offset-1));
   // Length 5, one memory, explicit maximum, 19 initial, 4096 pages (256 MiB).
   out.set([5,1,1,19,128,32],offset-1);
   out.set(src.subarray(offset+size),offset+size+2);
   return out;
  }
  offset+=size;
 }
 throw Error('Missing JMax memory declaration');
}
export async function startBounded(init){
 const response=await fetch('/wasm/jmax_wasm_bg.wasm',{credentials:'omit',mode:'same-origin'});
 if(!response.ok)throw Error('Cannot load the JMax engine');
 return init({module_or_path:boundedModule(await response.arrayBuffer())});
}
export function parseReport(raw){
 if(raw.length>48*1024*1024)throw Error('Result exceeds 48 Mi characters. Reduce the data or return a summary.');
 return JSON.parse(raw);
}
