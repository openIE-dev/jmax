import {rgb,clamp} from './field-model.js';

// Bisection on the physical grid supports unequal sample spacing.
export function cell(axis,x){
 let a=0,b=axis.length-1;
 while(b-a>1){const k=(a+b)>>1;if(axis[k]<=x)a=k;else b=k}
 return a
}
export function sample(m,x,y,z,out){
 const [X,Y,Z]=m.normalized;
 const i=cell(X,x),j=cell(Y,y),k=cell(Z,z);
 const u=clamp((x-X[i])/(X[i+1]-X[i]),0,1),v=clamp((y-Y[j])/(Y[j+1]-Y[j]),0,1),w=clamp((z-Z[k])/(Z[k+1]-Z[k]),0,1);
 const a=m.values,dy=m.nx,dz=dy*m.ny,r=i+dy*j+dz*k;
 const near=(a[r]*(1-u)+a[r+1]*u)*(1-v)+(a[r+dy]*(1-u)+a[r+dy+1]*u)*v;
 const far=(a[r+dz]*(1-u)+a[r+dz+1]*u)*(1-v)+(a[r+dz+dy]*(1-u)+a[r+dz+dy+1]*u)*v;
 out.id=r+Number(u>=.5)+dy*Number(v>=.5)+dz*Number(w>=.5);
 return near*(1-w)+far*w
}

// Orthographic volume integration. Stop at the clipped box, sample at
// interval midpoints and accumulate opacity from the camera into the field.
export function volumeImage(m,s,cam,w,h,limit){
 const ratio=Math.min(1,limit/Math.max(w,h));
 const canvas=document.createElement('canvas');
 const W=canvas.width=Math.ceil(w*ratio),H=canvas.height=Math.ceil(h*ratio);
 const ctx=canvas.getContext('2d'),img=ctx.createImageData(W,H);
 const bounds=s.clip.map((c,j)=>c.map(i=>m.normalized[j][i]));
 const ids=new Int32Array(W*H).fill(-1),colors=Array.from({length:256},(_,i)=>rgb(i/255));
 const {eye,right,up,scale,cx,cy}=cam,origin=[0,0,0],out={};
 const steps=clamp(Math.max(m.nx,m.ny,m.nz)*2,48,192);
 for(let py=0;py<H;py++)for(let px=0;px<W;px++){
  const u=((px+.5)*w/W-cx)/scale,v=(cy-(py+.5)*h/H)/scale;
  let low=-2,high=2;
  for(let j=0;j<3;j++){
   const p=origin[j]=u*right[j]+v*up[j];
   const a=bounds[j][0],b=bounds[j][1],dir=eye[j];
   if(Math.abs(dir)<1e-12){
    if(p<a||p>b){low=3;break}
   }else{
    const f=(a-p)/dir,g=(b-p)/dir;
    low=Math.max(low,Math.min(f,g));high=Math.min(high,Math.max(f,g))
   }
  }
  if(high<=low)continue;
  const id=px+W*py;
  const count=Math.max(2,Math.ceil((high-low)*steps)),delta=(high-low)/count;
  let r=0,g=0,b=0,remaining=1,best=0;
  for(let j=0;j<count&&remaining>.002;j++){
   const d=high-delta*(j+.5);
   const t=m.level(sample(m,origin[0]+eye[0]*d,origin[1]+eye[1]*d,origin[2]+eye[2]*d,out));
   const weight=remaining*(-Math.expm1(-delta*(.32+15*t*t)));
   if(weight>best){ids[id]=out.id;best=weight}
   const c=colors[clamp(Math.round(t*255),0,255)];
   r+=weight*c[0];g+=weight*c[1];b+=weight*c[2];remaining-=weight
  }
  const alpha=1-remaining;
  img.data[4*id]=r/alpha;img.data[4*id+1]=g/alpha;img.data[4*id+2]=b/alpha;img.data[4*id+3]=alpha*255
 }
 ctx.putImageData(img,0,0);
 return {href:canvas.toDataURL(),pick:(x,y)=>ids[Math.floor(y*H/h)*W+Math.floor(x*W/w)]}
}
