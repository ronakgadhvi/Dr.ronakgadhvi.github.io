/* Pure projected-coordinate display math. No coordinate transfer, geocoding, legal joins. */
(function(root,factory){
 const api=factory();
 if(typeof module==="object"&&module.exports)module.exports=api;
 else root.GCOMapCore=api;
})(typeof window!=="undefined"?window:this,()=>{
 "use strict";
 function bounds(polys){
  const b=[Infinity,Infinity,-Infinity,-Infinity];
  for(const poly of polys)for(const ring of poly)for(const [x,y] of ring){
   if(!Number.isFinite(x)||!Number.isFinite(y))throw Error("Nonfinite display coordinate");
   b[0]=Math.min(b[0],x);b[1]=Math.min(b[1],y);b[2]=Math.max(b[2],x);b[3]=Math.max(b[3],y);
  }
  return b.every(Number.isFinite)?b:null;
 }
 function extent(rows){if(!rows.length)return null;return rows.reduce((b,p)=>[Math.min(b[0],p.b[0]),Math.min(b[1],p.b[1]),Math.max(b[2],p.b[2]),Math.max(b[3],p.b[3])],[Infinity,Infinity,-Infinity,-Infinity])}
 function fit(b,w,h,pad=24){if(!b)return null;return {cx:(b[0]+b[2])/2,cy:(b[1]+b[3])/2,scale:Math.min(Math.max(1,w-2*pad)/Math.max(1,b[2]-b[0]),Math.max(1,h-2*pad)/Math.max(1,b[3]-b[1]))}}
 function worldAt(c,w,h,x,y){return [c.cx+(x-w/2)/c.scale,c.cy-(y-h/2)/c.scale]}
 function screenAt(c,w,h,x,y){return [(x-c.cx)*c.scale+w/2,(c.cy-y)*c.scale+h/2]}
 function viewport(c,w,h){const a=worldAt(c,w,h,0,h),b=worldAt(c,w,h,w,0);return [...a,...b]}
 function intersect(a,b){return a[0]<=b[2]&&a[2]>=b[0]&&a[1]<=b[3]&&a[3]>=b[1]}
 function pan(c,dx,dy){return {...c,cx:c.cx-dx/c.scale,cy:c.cy+dy/c.scale}}
 function zoom(c,factor,min,max){return {...c,scale:Math.min(max,Math.max(min,c.scale*factor))}}
 function ringTest(x,y,r){
  let inside=false;
  for(let i=0,j=r.length-1;i<r.length;j=i++){
   const [ax,ay]=r[j],[bx,by]=r[i],dx=bx-ax,dy=by-ay;
   if(dx!==0||dy!==0){
    // Sub-millimetre edge tolerance in native projected metre CRS, not pixels.
    const eps=1e-4,len=Math.hypot(dx,dy);
    if(x>=Math.min(ax,bx)-eps&&x<=Math.max(ax,bx)+eps&&y>=Math.min(ay,by)-eps&&y<=Math.max(ay,by)+eps&&Math.abs((x-ax)*dy-(y-ay)*dx)<=eps*len)return 0;
   }
   if((ay>y)!==(by>y)&&x<(bx-ax)*(y-ay)/(by-ay)+ax)inside=!inside;
  }
  return inside?1:-1;
 }
 function polygonTest(x,y,polys){
  let edge=false;
  for(const poly of polys){
   const outer=ringTest(x,y,poly[0]);
   if(outer===0){edge=true;continue}if(outer!==1)continue;
   let hole=false;
   for(let i=1;i<poly.length;i++){
    const test=ringTest(x,y,poly[i]);if(test===0){edge=true;hole=true;break}if(test===1){hole=true;break}
   }
   if(!hole)return 1;
  }
  return edge?0:-1;
 }
 function hit(rows,x,y){
  const hits=new Map();let edge=false;
  for(let i=rows.length-1;i>=0;i--){
   const p=rows[i],b=p.b;
   if(x<b[0]-1e-4||x>b[2]+1e-4||y<b[1]-1e-4||y>b[3]+1e-4)continue;
   const test=polygonTest(x,y,p.polys);
   if(test===0)edge=true;
   if(test===1&&!hits.has(p.id))hits.set(p.id,p);
  }
  if(hits.size===1&&!edge)return {feature:hits.values().next().value,ambiguous:false};
  return {feature:null,ambiguous:hits.size>1||edge};
 }
 return {bounds,extent,fit,worldAt,screenAt,viewport,intersect,pan,zoom,ringTest,polygonTest,hit};
});
