"""Synthetic FITS fixtures and independent Astropy numerical references. No science data."""
from pathlib import Path
import json
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
D=Path(__file__).parent/'data';D.mkdir(exist_ok=True)
def header(unit):
 h=fits.Header();h['BUNIT']=unit;h['CTYPE1']='RA---TAN';h['CTYPE2']='DEC--TAN';h['CUNIT1']='deg';h['CUNIT2']='deg';h['CRPIX1']=64.5;h['CRPIX2']=48.5;h['CRVAL1']=150.;h['CRVAL2']=2.;h['CD1_1']=-0.00025;h['CD1_2']=0.00003;h['CD2_1']=0.00002;h['CD2_2']=0.00025;h['RADESYS']='ICRS';h['ORIGIN']='Kalinova synthetic fixture';h['SYNTHET']=True;return h
y,x=np.mgrid[:96,:128]
a=40+0.15*x+0.2*y+1800*np.exp(-((x-61)**2/130+(y-46)**2/80))+600*np.exp(-((x-25)**2+(y-72)**2)/4)+400*np.exp(-((x-101)**2+(y-24)**2)/3)
a=a.astype('float32');a[0,0]=np.nan
fits.PrimaryHDU(a,header('adu')).writeto(D/'synthetic-optical.fits',overwrite=True,checksum=True)
rng=np.random.default_rng(20261209);b=rng.poisson(.7+17*np.exp(-((x-67)**2+(y-49)**2)/20)+3*np.exp(-((x-42)**2/160+(y-40)**2/50))).astype('int16')
fits.HDUList([fits.PrimaryHDU(),fits.ImageHDU(b,header('count'),name='COUNTS'),fits.ImageHDU(np.full((96,128),1000,dtype='float32'),header('s'),name='EXPOSURE')]).writeto(D/'synthetic-xray.fits',overwrite=True,checksum=True)
c=np.arange(12,dtype='float64').reshape(3,4);c[1,1]=np.nan
h=header('adu');h['CRPIX1']=2;h['CRPIX2']=2
fits.PrimaryHDU(c,h).writeto(D/'known-pixels.fits',overwrite=True,checksum=True)
refs={}
for name in ['synthetic-optical.fits','synthetic-xray.fits','known-pixels.fits']:
 with fits.open(D/name) as hdus:
  for i,hdu in enumerate(hdus):
   if hdu.data is None or hdu.data.ndim!=2:continue
   points=[[0,0],[1,1],[min(30,hdu.data.shape[1]-1),min(20,hdu.data.shape[0]-1)]]
   refs[f'{name}:{i}']={'points':[dict(x=px,y=py,value=float(hdu.data[py,px]) if np.isfinite(hdu.data[py,px]) else None,sky=WCS(hdu.header).all_pix2world([[px,py]],0)[0].tolist()) for px,py in points]}
(D/'reference.json').write_text(json.dumps(refs,indent=2,allow_nan=False)+'\n')
# Extra format fixtures exercise endian, scaling, BLANK, PC+CDELT and missing WCS.
for label,dtype in [('u8','uint8'),('i16','int16'),('i32','int32'),('f32','float32'),('f64','float64')]:
 fits.PrimaryHDU(np.arange(12,dtype=dtype).reshape(3,4)).writeto(D/f'format-{label}.fits',overwrite=True)
s=fits.PrimaryHDU(np.array([[0,1],[-32768,3]],dtype='int16'));s.header['BSCALE']=2;s.header['BZERO']=10;s.header['BLANK']=-32768;s.writeto(D/'scaled-blank.fits',overwrite=True)
fits.PrimaryHDU(np.zeros((2,3,4),dtype='float32')).writeto(D/'unsupported-cube.fits',overwrite=True)
(D/'invalid.fits').write_bytes(b'Not a FITS file')
