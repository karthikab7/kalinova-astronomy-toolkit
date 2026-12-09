"""Browser acceptance checks. Set IMAGE_BASE to the served workbench URL."""
from pathlib import Path
import json, os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
BASE=os.environ.get('IMAGE_BASE','http://127.0.0.1:8004/').rstrip('/')+'/'
with sync_playwright() as p:
 b=p.chromium.launch(headless=True)
 page=b.new_page(viewport={'width':1440,'height':1100})
 errors=[];outbound=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('request',lambda r:outbound.append((r.method,r.url)))
 page.goto(BASE+'image.html')
 page.get_by_text('synthetic-optical.fits · synthetic example',exact=False).wait_for()
 assert page.locator('#hdu').input_value()=='0'
 for key,val in [('probe-x','1'),('probe-y','1')]:page.locator('#'+key).fill(val)
 page.get_by_role('button',name='Inspect pixel',exact=True).click()
 assert 'RA=' in page.locator('#readout').inner_text()
 page.locator('#stretch').select_option('log');page.locator('#colormap').select_option('gray')
 page.get_by_role('button',name='Zoom in',exact=True).click();page.get_by_role('button',name='Fit to view',exact=True).click()
 # Numeric region controls also provide a keyboard-accessible region workflow.
 page.locator('#region-x').fill('61');page.locator('#region-y').fill('46');page.locator('#radius').fill('10')
 page.get_by_role('button',name='Add region',exact=True).click()
 page.locator('#canvas').focus();page.keyboard.press('Shift+ArrowRight');page.keyboard.press('ArrowRight');page.keyboard.press('+');page.keyboard.press('f')
 page.locator('#stretch').select_option('asinh');page.locator('#colormap').select_option('inferno')
 page.locator('#canvas').screenshot(path=str(ROOT/'assets/image-preview.png'))
 page.screenshot(path=str(ROOT/'assets/image-workspace.png'),full_page=True)
 # Known-pixel fixture: verify a real download independently of UI formatting.
 page.locator('#file').set_input_files(ROOT/'images/data/known-pixels.fits')
 page.get_by_text('known-pixels.fits · user upload',exact=False).wait_for()
 page.locator('#probe-x').fill('1');page.locator('#probe-y').fill('1');page.get_by_role('button',name='Inspect pixel',exact=True).click()
 assert 'non-finite' in page.locator('#readout').inner_text()
 page.locator('#region-x').fill('1');page.locator('#region-y').fill('1');page.locator('#radius').fill('1');page.get_by_role('button',name='Add region',exact=True).click()
 page.locator('#region-type').select_option('box');page.locator('#region-width').fill('2');page.locator('#region-height').fill('2');page.get_by_role('button',name='Add region',exact=True).click()
 with page.expect_download() as d:page.get_by_role('button',name='Export regions & statistics',exact=True).click()
 result=json.loads(Path(d.value.path()).read_text())
 assert result['regions'][0]['statistics']['sum']==20
 assert result['regions'][0]['statistics']['finite']==4
 assert result['regions'][1]['statistics']['sum']==40
 assert result['regions'][1]['statistics']['nonfinite']==1
 assert result['hdu']['index']==0 and result['unit']=='adu' and len(result['input_sha256'])==64
 assert result['wcs']['valid'] and 'ICRS' in result['wcs']['frame']
 # Independent cursor mapping at opposite corners of the known 4x3 image.
 box=page.locator('#canvas').bounding_box();scale=min(box['width']/4,box['height']/3)*.93
 px=(box['width']-4*scale)/2;py=(box['height']-3*scale)/2
 for x,y,value in [(0,0,'0.0000000'),(3,2,'11.000000')]:
  page.mouse.move(box['x']+px+(x+.5)*scale,box['y']+py+(3-y-.5)*scale)
  text=page.locator('#readout').inner_text()
  assert f'X={x}, Y={y}' in text and f'value={value}' in text,text
 # Invalid display limits do not rewrite exported settings from the last valid render.
 page.locator('#low').fill('0');page.locator('#low').dispatch_event('change')
 page.locator('#high').fill('11');page.locator('#high').dispatch_event('change')
 page.locator('#high').fill('-1');page.locator('#high').dispatch_event('change')
 page.get_by_role('alert').get_by_text('Display limits must be finite',exact=False).wait_for()
 with page.expect_download() as d:page.get_by_role('button',name='Export regions & statistics',exact=True).click()
 exported=json.loads(Path(d.value.path()).read_text())
 assert exported['display']['low']==0 and exported['display']['high']==11
 page.locator('#high').fill('11');page.locator('#high').dispatch_event('change')
 # Failure retains previous image and reports rejection.
 page.locator('#file').set_input_files(ROOT/'images/data/invalid.fits')
 page.get_by_role('alert').get_by_text('Not a complete FITS',exact=False).wait_for()
 assert 'previous image retained: known-pixels.fits' in page.locator('#status').inner_text()
 page.locator('#file').set_input_files(ROOT/'images/data/unsupported-cube.fits')
 page.get_by_role('alert').get_by_text('No supported 2D image HDU',exact=False).wait_for()
 page.locator('#example').select_option('xray');page.get_by_role('button',name='Load example',exact=True).click()
 page.get_by_text('synthetic-xray.fits · synthetic example',exact=False).wait_for()
 assert page.locator('#hdu').input_value()=='1'
 page.locator('#hdu').select_option('2')
 assert 'HDU 2 EXPOSURE' in page.locator('#status').inner_text()
 page.locator('#probe-x').fill('0');page.locator('#probe-y').fill('0');page.get_by_role('button',name='Inspect pixel',exact=True).click()
 assert 'value=1000.0000 s' in page.locator('#readout').inner_text()
 page.locator('#hdu').select_option('1')
 # Pan and draw both region shapes using actual pointer events.
 for mode in ['pan','circle','box']:
  page.locator('#mode').select_option(mode);box=page.locator('#canvas').bounding_box()
  page.mouse.move(box['x']+box['width']*.4,box['y']+box['height']*.4);page.mouse.down()
  page.mouse.move(box['x']+box['width']*.5,box['y']+box['height']*.55,steps=8);page.mouse.up()
 assert page.locator('#regions option').count()==2
 page.get_by_role('button',name='Hide metadata & regions',exact=True).click()
 assert not page.locator('#metadata').is_visible()
 page.get_by_role('button',name='Show metadata & regions',exact=True).click()
 page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(300)
 assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 # Example-only home loads after real preview was captured.
 page.goto(BASE)
 assert page.locator('.preview img').evaluate('(i)=>Math.abs(i.getBoundingClientRect().width/i.getBoundingClientRect().height-i.naturalWidth/i.naturalHeight)<0.01')
 page.get_by_role('link',name='Try an example',exact=True).click()
 page.get_by_role('heading',name='FITS Image Viewer',exact=True).wait_for()
 assert not errors,errors
 assert all(method=='GET' for method,url in outbound),'Unexpected file/data submission'
 b.close()
 print('PASS browser: examples, HDUs, pixel/WCS probe, display controls, keyboard pan/zoom, circle/box pointer + numeric masks, known sums, JSON export/hash, invalid/cube rejection, panel collapse, mobile and home navigation; no data submissions.')
