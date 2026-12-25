// Data behind Figures 2 (coupling) and 5 (145 MHz prototype), with the engine taken from the page.
// usage: node compute.js   -> writes coup.json and build.json
const fs=require('fs'),path=require('path');
const h=fs.readFileSync(path.join(__dirname,'../../../antenna-lab2.html'),'utf8');
const part=(a,b)=>h.slice(h.indexOf(a),h.indexOf(b));
const {solveMoM,farfield}=new Function(part('function distPointSeg','// Auto-detect Yagi')+part('const C = 299792458','// =================== APP STATE')+'\nreturn {solveMoM,farfield};')();
const lam=299.792458/145, wire=(p,q,n,a)=>({x1:p[0],y1:p[1],z1:p[2],x2:q[0],y2:q[1],z2:q[2],radius:a,nseg:n});
const el=(L,x)=>wire([x*lam,0,-L*lam/2],[x*lam,0,L*lam/2],20,.0008*lam);
const yagi=[el(.51,-.25),el(.47,0),el(.44,.15)], coup={};
for(const on of [true,false]){
  const r=solveMoM(yagi,145,[0,0,0],'free',{coupling:on}), F=farfield(r.model,r.I,r.k,'free'), pat=[];
  for(let a=0;a<=360;a++)pat.push([a,F.Emag(Math.PI/2,a*Math.PI/180)]);
  coup[on]={Z:r.Z.map(l=>l.map(z=>Math.hypot(z[0],z[1]))),I:r.I.map(z=>Math.hypot(z[0],z[1])),pat};
}
fs.writeFileSync(path.join(__dirname,'coup.json'),JSON.stringify(coup));
// 49 cm vertical, four 50 cm radials, 2.5 mm2 copper wire (radius 0.892 mm), 20 segments per wire
const a=Math.sqrt(2.5/Math.PI)/1000, build={};
for(const t of [0,37,45]){
  const c=.5*Math.cos(t*Math.PI/180), s=-.5*Math.sin(t*Math.PI/180);
  const w=[wire([0,0,0],[0,0,.49],20,a)].concat([[1,0],[-1,0],[0,1],[0,-1]].map(([x,y])=>wire([0,0,0],[c*x,c*y,s],20,a)));
  build[t]=[];for(let f=130;f<=160;f++){const z=solveMoM(w,f,[0,0,0],'free',{}).Zin;build[t].push([f,z[0],z[1]]);}
}
fs.writeFileSync(path.join(__dirname,'build.json'),JSON.stringify(build));
