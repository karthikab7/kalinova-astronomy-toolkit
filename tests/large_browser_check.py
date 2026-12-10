"""Large-file mode browser check. Builds a >32 MiB FITS file in a temporary folder and
uploads it to the served viewer (IMAGE_BASE, default http://127.0.0.1:8004/)."""
from pathlib import Path
import hashlib, json, os, tempfile
import numpy as np
from astropy.io import fits
from playwright.sync_api import sync_playwright
BASE=os.environ.get('IMAGE_BASE','http://127.0.0.1:8004/').rstrip('/')+'/'
tmp=Path(tempfile.mkdtemp());path=tmp/'large-3000.fits'
y,x=np.mgrid[0:3000,0:3000];a=(x*0.5-y*0.25+np.hypot(x-1800,y-1200)*0.01).astype('>f4')
h=fits.Header();h['BUNIT']='count'
for k,v in dict(CTYPE1='RA---TAN',CTYPE2='DEC--TAN',CRPIX1=1500.5,CRPIX2=1500.5,CRVAL1=201.365,CRVAL2=-43.019,CD1_1=-1e-4,CD1_2=0.0,CD2_1=0.0,CD2_2=1e-4,RADESYS='ICRS').items():h[k]=v
fits.PrimaryHDU(a,h).writeto(path)
assert path.stat().st_size>32*2**20
with sync_playwright() as p:
 b=p.chromium.launch(headless=True);page=b.new_page(viewport={'width':1440,'height':1100})
 errors=[];posts=[]
 page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:r.method!='GET' and posts.append(r.url))
 page.goto(BASE+'image.html');page.get_by_text('synthetic-optical.fits · synthetic example',exact=False).wait_for()
 page.locator('#file').set_input_files(path)
 page.get_by_text('large-3000.fits · user upload',exact=False).wait_for(timeout=60000)
 status=page.locator('#status').inner_text();assert 'large-file mode (2×2 display binning)' in status,status
 page.locator('#probe-x').fill('1800');page.locator('#probe-y').fill('1200');page.get_by_role('button',name='Inspect pixel',exact=True).click()
 text=page.locator('#readout').inner_text();assert float(a[1200,1800])==600.0 and 'value=600.00000' in text,text
 assert 'RA=' in text
 page.locator('#region-x').fill('1000');page.locator('#region-y').fill('2000');page.locator('#radius').fill('25');page.get_by_role('button',name='Add region',exact=True).click()
 with page.expect_download(timeout=60000) as d:page.get_by_role('button',name='Export regions & statistics',exact=True).click()
 out=json.loads(Path(d.value.path()).read_text())
 mask=np.hypot(x-1000,y-2000)<=25;vals=a[mask].astype('f8')
 st=out['regions'][0]['statistics']
 assert st['pixels']==int(mask.sum()) and abs(st['sum']-vals.sum())<1e-6*abs(vals.sum()) and abs(st['median']-np.median(vals))<1e-9,st
 assert out['input_sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
 assert out['display_preview']['bin_factor']==2 and out['hdu']['width']==3000
 page.locator('#canvas').screenshot(path=str(tmp/'large-preview.png'))
 assert not errors,errors;assert not posts,posts
 b.close()
print('PASS large-file mode:',path.stat().st_size//2**20,'MiB upload, 2x2 binned display, full-resolution readout/region stats match NumPy, SHA-256 matches; no uploads. Screenshot:',tmp/'large-preview.png')
