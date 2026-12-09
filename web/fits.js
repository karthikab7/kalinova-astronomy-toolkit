/* FITS image adapter v1. Pure calculation layer, shared by browser and Node tests. */
export const MAX_BYTES=32*1024*1024, MAX_PIXELS=2048*2048;
const supported=[8,16,32,-32,-64];
function valueOf(card){
 const s=card.slice(10).trim();
 if(s.startsWith("'")){let out='';for(let i=1;i<s.length;i++){if(s[i]==="'"){if(s[i+1]==="'"){out+="'";i++;}else break;}else out+=s[i];}return out.trim();}
 const token=s.split('/')[0].trim();if(token==='T')return true;if(token==='F')return false;
 const n=Number(token.replace(/[dD]/,'E'));return token!==''&&Number.isFinite(n)?n:token;
}
export function parseFits(buffer){
 if(!(buffer instanceof ArrayBuffer)||buffer.byteLength<2880)throw Error('Not a complete FITS file: at least one 2880-byte block is required.');
 if(buffer.byteLength>MAX_BYTES)throw Error('File exceeds the 32 MiB browser limit.');
 const bytes=new Uint8Array(buffer),decoder=new TextDecoder('ascii');let offset=0;const hdus=[];
 while(offset<buffer.byteLength){
  if(hdus.length>=64)throw Error('More than 64 HDUs are outside this adapter limit.');
  let pos=offset,header={},end=false;
  for(let cards=0;cards<10000&&pos+80<=buffer.byteLength;cards++,pos+=80){
   const card=decoder.decode(bytes.subarray(pos,pos+80)),key=card.slice(0,8).trim();
   if(cards===0&&((!hdus.length&&key!=='SIMPLE')||(hdus.length&&key!=='XTENSION')))throw Error('Expected SIMPLE primary header or XTENSION extension header.');
   if(key==='END'){pos+=80;end=true;break;}
   if(card[8]==='=')header[key]=valueOf(card);
  }
  if(!end)throw Error('Missing END card or truncated FITS header.');
  if(!hdus.length&&header.SIMPLE!==true)throw Error('SIMPLE must be true.');
  if(header.GROUPS===true)throw Error('Random-group FITS files are not supported.');
  const bitpix=header.BITPIX,naxis=header.NAXIS;
  if(![8,16,32,64,-32,-64].includes(bitpix)||!Number.isInteger(naxis)||naxis<0||naxis>9)throw Error('Invalid BITPIX or NAXIS.');
  const dims=[];for(let i=1;i<=naxis;i++){const n=header['NAXIS'+i];if(!Number.isSafeInteger(n)||n<0)throw Error('Invalid image dimensions.');dims.push(n);}
  const pcount=header.PCOUNT??0,gcount=header.GCOUNT??1;
  if(!Number.isSafeInteger(pcount)||pcount<0||!Number.isSafeInteger(gcount)||gcount<1)throw Error('Invalid PCOUNT/GCOUNT.');
  const pixels=naxis?dims.reduce((a,b)=>a*b,1):0;
  const nbytes=(pixels+pcount)*gcount*Math.abs(bitpix)/8;
  const dataOffset=Math.ceil(pos/2880)*2880,next=dataOffset+Math.ceil(nbytes/2880)*2880;
  if(!Number.isSafeInteger(nbytes)||next>buffer.byteLength||next<=offset)throw Error('Truncated or oversized FITS data block.');
  const type=hdus.length?String(header.XTENSION).trim():'PRIMARY';
  let reason='';
  if(!['PRIMARY','IMAGE'].includes(type))reason='Table/compressed/other extension: not an image adapter.';
  else if(naxis!==2)reason='Only two-dimensional image arrays are supported.';
  else if(!dims[0]||!dims[1])reason='Empty image.';
  else if(pixels>MAX_PIXELS)reason='Image exceeds 4,194,304 pixels.';
  else if(!supported.includes(bitpix))reason='64-bit integer images are not supported (precision limit).';
  else if(pcount!==0||gcount!==1)reason='Non-standard image group parameters.';
  const hdu={index:hdus.length,name:String(header.EXTNAME||type),type,header,bitpix,dims,dataOffset,nbytes,supported:!reason,reason};
  hdus.push(hdu);offset=next;
 }
 return hdus;
}
export function decodeImage(buffer,hdu){
 if(!hdu.supported)throw Error(hdu.reason);
 const width=hdu.dims[0],height=hdu.dims[1],data=new Float64Array(width*height),view=new DataView(buffer);
 const bscale=hdu.header.BSCALE??1,bzero=hdu.header.BZERO??0;
 if(!Number.isFinite(bscale)||!Number.isFinite(bzero))throw Error('Invalid BSCALE/BZERO.');
 const readers={8:'getUint8',16:'getInt16',32:'getInt32','-32':'getFloat32','-64':'getFloat64'};
 for(let i=0;i<data.length;i++){
  const raw=view[readers[hdu.bitpix]](hdu.dataOffset+i*Math.abs(hdu.bitpix)/8,false);
  data[i]=(hdu.bitpix>0&&raw===hdu.header.BLANK)?NaN:raw*bscale+bzero;
 }
 return {width,height,data,unit:String(hdu.header.BUNIT||'unspecified'),hdu};
}
export function wcsInfo(header){
 const unsupported=reason=>({valid:false,reason});
 if(header.CTYPE1!=='RA---TAN'||header.CTYPE2!=='DEC--TAN')return unsupported('Sky readout requires undistorted RA---TAN / DEC--TAN axes in this release.');
 if(Object.keys(header).some(k=>/^(A_|B_|AP_|BP_|PV[12]_|CPDIS|DP[12]|D2IM)/.test(k)))return unsupported('Distortion/lookup metadata present; sky readout disabled.');
 if(header.WCSAXES!==undefined&&header.WCSAXES!==2)return unsupported('Only a two-axis WCS is supported.');
 if((header.CUNIT1??'deg')!=='deg'||(header.CUNIT2??'deg')!=='deg')return unsupported('WCS angular units must be degrees.');
 const frame=String(header.RADESYS||header.RADECSYS||(header.EQUINOX!==undefined?'FK5':'ICRS')).toUpperCase();
 if(!['ICRS','FK5'].includes(frame)||(frame==='FK5'&&(header.EQUINOX??2000)!==2000))return unsupported('Only ICRS or FK5 J2000 celestial metadata is supported.');
 const ref=['CRPIX1','CRPIX2','CRVAL1','CRVAL2'].map(k=>header[k]);
 if(!ref.every(Number.isFinite)||Math.abs(ref[3])>=90)return unsupported('Missing/invalid WCS reference coordinates.');
 if((header.LONPOLE!==undefined&&header.LONPOLE!==180)||(header.LATPOLE!==undefined&&header.LATPOLE!==90))return unsupported('Non-default native pole rotation is not supported.');
 let cd;
 if(Object.keys(header).some(k=>/^CD[12]_[12]$/.test(k)))cd=[header.CD1_1??0,header.CD1_2??0,header.CD2_1??0,header.CD2_2??0];
 else if(Number.isFinite(header.CDELT1)&&Number.isFinite(header.CDELT2))cd=[header.CDELT1*(header.PC1_1??1),header.CDELT1*(header.PC1_2??0),header.CDELT2*(header.PC2_1??0),header.CDELT2*(header.PC2_2??1)];
 else return unsupported('Missing CD matrix or CDELT scale.');
 if(header.CROTA1!==undefined||header.CROTA2!==undefined)return unsupported('Legacy CROTA rotation is not supported; provide CD or PC metadata.');
 if(!cd.every(Number.isFinite)||Math.abs(cd[0]*cd[3]-cd[1]*cd[2])<1e-30)return unsupported('Invalid or singular WCS matrix.');
 return {valid:true,frame:frame==='FK5'?'FK5 J2000':header.RADESYS||header.RADECSYS?'ICRS':'ICRS (FITS default; no RADESYS)',ref,cd};
}
export function skyAt(header,x,y){
 const w=wcsInfo(header);if(!w.valid)return null;
 const rad=Math.PI/180,[px,py,ra,dec]=w.ref,[a,b,c,d]=w.cd;
 const dx=x+1-px,dy=y+1-py,xi=(a*dx+b*dy)*rad,eta=(c*dx+d*dy)*rad;
 const r=ra*rad,de=dec*rad,den=Math.cos(de)-eta*Math.sin(de);
 const lon=r+Math.atan2(xi,den),lat=Math.atan2(Math.sin(de)+eta*Math.cos(de),Math.hypot(den,xi));
 if(!Number.isFinite(lon)||!Number.isFinite(lat))return null;
 return {ra:((lon/rad)%360+360)%360,dec:lat/rad,frame:w.frame};
}
export function regionStats(image,region){
 const {x,y}=region;
 if(![x,y].every(Number.isFinite)||!['circle','box'].includes(region.type))throw Error('Region needs finite pixel centre and circle/box type.');
 if(region.type==='circle'&&(!Number.isFinite(region.radius)||region.radius<=0))throw Error('Circle radius must be positive.');
 if(region.type==='box'&&(![region.width,region.height].every(Number.isFinite)||region.width<=0||region.height<=0))throw Error('Box width and height must be positive.');
 const rx=region.type==='circle'?region.radius:region.width/2,ry=region.type==='circle'?region.radius:region.height/2;
 const inside=(px,py)=>region.type==='circle'?Math.hypot(px-x,py-y)<=region.radius:Math.abs(px-x)<=rx&&Math.abs(py-y)<=ry;
 let pixels=0;const values=[];
 for(let py=Math.max(0,Math.ceil(y-ry));py<=Math.min(image.height-1,Math.floor(y+ry));py++)for(let px=Math.max(0,Math.ceil(x-rx));px<=Math.min(image.width-1,Math.floor(x+rx));px++)if(inside(px,py)){pixels++;const v=image.data[py*image.width+px];if(Number.isFinite(v))values.push(v);}
 const clipped=x-rx<-.5||y-ry<-.5||x+rx>image.width-.5||y+ry>image.height-.5;
 if(!values.length)return {pixels,finite:0,nonfinite:pixels,sum:null,mean:null,median:null,min:null,max:null,std_population:null,clipped,unit:image.unit};
 let sum=0,mean=0,m2=0,n=0,min=Infinity,max=-Infinity;for(const v of values){sum+=v;n++;const delta=v-mean;mean+=delta/n;m2+=delta*(v-mean);min=Math.min(min,v);max=Math.max(max,v);}
 values.sort((a,b)=>a-b);const k=Math.floor(n/2),median=n%2?values[k]:(values[k-1]+values[k])/2;
 if(![sum,mean,m2].every(Number.isFinite))throw Error('Numeric overflow in statistics; use a smaller or rescaled image.');
 return {pixels,finite:n,nonfinite:pixels-n,sum,mean,median,min,max,std_population:Math.sqrt(Math.max(0,m2/n)),clipped,unit:image.unit};
}
export function autoLimits(image){
 const values=[];const stride=Math.max(1,Math.ceil(image.data.length/100000));
 for(let i=0;i<image.data.length;i+=stride)if(Number.isFinite(image.data[i]))values.push(image.data[i]);
 if(!values.length)return [0,1];values.sort((a,b)=>a-b);let lo=values[Math.floor((values.length-1)*.01)],hi=values[Math.floor((values.length-1)*.995)];
 if(lo===hi){const delta=Math.max(Math.abs(lo)*.01,1);lo-=delta;hi+=delta;}return [lo,hi];
}
export function normalized(value,low,high,stretch){
 if(!Number.isFinite(value))return null;const t=Math.max(0,Math.min(1,(value-low)/(high-low)));
 return stretch==='log'?Math.log1p(1000*t)/Math.log(1001):stretch==='asinh'?Math.asinh(10*t)/Math.asinh(10):stretch==='sqrt'?Math.sqrt(t):t;
}
export function rgb(t,map){
 if(t===null)return [71,40,91];
 if(map==='gray')return [t,t,t].map(x=>Math.round(255*x));
 const stops=map==='viridis'?[[.267,.005,.329],[.23,.322,.546],[.128,.567,.551],[.369,.789,.383],[.993,.906,.144]]:[[.001,.001,.014],[.342,.062,.429],[.735,.216,.33],[.978,.558,.035],[.988,.998,.645]];
 const pos=t*(stops.length-1),i=Math.min(stops.length-2,Math.floor(pos)),f=pos-i;return stops[i].map((v,k)=>Math.round(255*(v*(1-f)+stops[i+1][k]*f)));
}
