import test from 'node:test';import assert from 'node:assert/strict';import fs from 'node:fs';import crypto from 'node:crypto';
import {parseFits,parseFitsBlob,decodeImage,readImage,regionStats,autoLimits,MAX_PIXELS} from '../web/fits.js';
import {Sha256,sha256Blob} from '../web/sha256.js';
const root=new URL('../images/data/',import.meta.url);
const read=name=>{const b=fs.readFileSync(new URL(name,root));return b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength);};
// Minimal FITS writer: primary 2D image, big-endian data, padded to 2880-byte blocks.
function fits(width,height,bitpix,value,extra={}){
 const cards={SIMPLE:'T',BITPIX:bitpix,NAXIS:2,NAXIS1:width,NAXIS2:height,...extra};
 let h=Object.entries(cards).map(([k,v])=>(k.padEnd(8)+'= '+String(v).padStart(20)).padEnd(80)).join('')+'END'.padEnd(80);
 h=h.padEnd(Math.ceil(h.length/2880)*2880);const size=Math.abs(bitpix)/8,n=width*height,dataLen=Math.ceil(n*size/2880)*2880;
 const buf=new ArrayBuffer(h.length+dataLen),u=new Uint8Array(buf),v=new DataView(buf,h.length);for(let i=0;i<h.length;i++)u[i]=h.charCodeAt(i);
 const set={8:'setUint8',16:'setInt16',32:'setInt32','-32':'setFloat32','-64':'setFloat64'}[bitpix];
 for(let y=0;y<height;y++)for(let x=0;x<width;x++)v[set]((y*width+x)*size,value(x,y),false);return buf;
}
const fixtures=['synthetic-optical.fits','synthetic-xray.fits','known-pixels.fits','scaled-blank.fits','unsupported-cube.fits',...['u8','i16','i32','f32','f64'].map(n=>`format-${n}.fits`)];
test('Blob header scan agrees with in-memory parser on every fixture',async()=>{for(const name of fixtures){const b=read(name);assert.deepEqual(await parseFitsBlob(new Blob([b])),parseFits(b),name);}
 await assert.rejects(parseFitsBlob(new Blob([read('invalid.fits')])));const b=read('synthetic-optical.fits');await assert.rejects(parseFitsBlob(new Blob([b.slice(0,b.byteLength-100)])));});
test('Slice reader returns identical full-resolution pixels for normal images',async()=>{for(const name of fixtures.filter(n=>n!=='unsupported-cube.fits')){const b=read(name);const hs=parseFits(b);for(const h of hs.filter(h=>h.supported)){const a=decodeImage(b,h),c=await readImage(new Blob([b]),h);assert.equal(c.preview,undefined);assert.deepEqual([...c.data].map(String),[...a.data].map(String),name);}}});
test('Large image: full-resolution values, binned preview, exact region statistics',async()=>{
 const W=2101,H=2100,val=(x,y)=>Math.fround(x*0.5-y*0.25+(x*y%7));const buf=fits(W,H,-32,val);
 assert.ok(W*H>MAX_PIXELS);assert.equal(parseFits(buf)[0].supported,false);
 const [h]=await parseFitsBlob(new Blob([buf]));assert.ok(h.supported);const im=await readImage(new Blob([buf]),h);
 assert.equal(im.preview.factor,2);assert.equal(im.preview.width,1051);assert.equal(im.preview.height,1050);
 for(const [x,y] of [[0,0],[W-1,0],[0,H-1],[W-1,H-1],[1234,567]])assert.equal(im.get(y*W+x),val(x,y));
 const block=(bx,by)=>{let s=0,n=0;for(let y=2*by;y<Math.min(H,2*by+2);y++)for(let x=2*bx;x<Math.min(W,2*bx+2);x++){s+=val(x,y);n++;}return s/n;};
 for(const [bx,by] of [[0,0],[1050,0],[1050,1049],[300,700]])assert.ok(Math.abs(im.preview.data[by*1051+bx]-block(bx,by))<1e-9);
 const r={type:'circle',x:1500.3,y:900.7,radius:12.5},s=regionStats(im,r);let sum=0,n=0;
 for(let y=0;y<H;y++)for(let x=0;x<W;x++)if(Math.hypot(x-r.x,y-r.y)<=r.radius){sum+=val(x,y);n++;}
 assert.equal(s.pixels,n);assert.ok(Math.abs(s.sum-sum)<1e-6*Math.abs(sum));
 const [lo,hi]=autoLimits(im);assert.ok(Number.isFinite(lo)&&lo<hi);
 assert.throws(()=>regionStats({width:5000,height:5000,length:25e6,get:()=>1,unit:'x'},{type:'box',x:2500,y:2500,width:4200,height:4200}),/smaller region/);
 assert.equal(regionStats(im,{type:'box',x:1050,y:1050,width:4200,height:4200}).pixels,W*H);});
test('Large integer image: BSCALE/BZERO and BLANK on the lazy path',async()=>{
 const W=2049,H=2049,val=(x,y)=>(x===5&&y===7)?-32768:((x+3*y)%1000);const buf=fits(W,H,16,val,{BSCALE:2,BZERO:10,BLANK:-32768});
 const blob=new Blob([buf]),[h]=await parseFitsBlob(blob),im=await readImage(blob,h);assert.ok(im.preview);
 assert.ok(Number.isNaN(im.get(7*W+5)));assert.equal(im.get(3*W+4),((4+9)%1000)*2+10);assert.equal(im.get(H*W-1),((W-1+3*(H-1))%1000)*2+10);});
test('Streaming SHA-256 matches Node crypto',async()=>{for(const n of [0,1,55,56,63,64,65,1000,99991]){const b=crypto.randomBytes(n),s=new Sha256();s.update(b.subarray(0,n>>1));s.update(b.subarray(n>>1));assert.equal(s.hex(),crypto.createHash('sha256').update(b).digest('hex'));}
 const b=read('synthetic-xray.fits');assert.equal(await sha256Blob(new Blob([b])),crypto.createHash('sha256').update(Buffer.from(b)).digest('hex'));});
