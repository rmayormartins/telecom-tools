// Runs the solver embedded in antenna-lab2.html (no browser) on a list of antennas.
// usage: node solve.js cases.json results.json [path/to/antenna-lab2.html]
const fs=require('fs'),path=require('path');
const h=fs.readFileSync(process.argv[4]||path.join(__dirname,'../../antenna-lab2.html'),'utf8');
const part=(a,b)=>h.slice(h.indexOf(a),h.indexOf(b));
const src=part('function distPointSeg','// Auto-detect Yagi')+part('const C = 299792458','// =================== APP STATE')+'\nreturn {solveMoM,farfield};';
const {solveMoM,farfield}=new Function(src)();
const out=JSON.parse(fs.readFileSync(process.argv[2])).map(c=>{
  const t0=process.hrtime.bigint(), r=solveMoM(c.wires,c.f,c.feed,c.ground), F=farfield(r.model,r.I,r.k,c.ground);
  const back=F.Emag(F.thB,F.phB+Math.PI);
  return {R:r.Zin[0],X:r.Zin[1],D:10*Math.log10(F.D),fb:10*Math.log10(F.umax/Math.max(back,1e-30)),
    agt:r.Iin?F.prad/(0.5*r.Iin[0]):null,N:r.N,ms:Number(process.hrtime.bigint()-t0)/1e6};});
fs.writeFileSync(process.argv[3],JSON.stringify(out));
