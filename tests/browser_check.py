"""End-to-end local release check. Install Playwright/Chromium separately."""
import csv,json,os
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
BASE=os.environ.get('TOOLKIT_URL','http://127.0.0.1:8502')
def read_download(page,label):
 with page.expect_download() as d:page.get_by_role('button',name=label,exact=True).click()
 return Path(d.value.path()).read_text()
def enter(page,label,value):
 page.get_by_role('spinbutton',name=label,exact=True).fill(str(value))
 page.get_by_role('spinbutton',name=label,exact=True).press('Enter')
 page.wait_for_timeout(600)
def choose(page,label,value):
 page.get_by_role('combobox',name=label,exact=True).click()
 page.get_by_role('option',name=value,exact=True).click()
def zoom(page):
 box=page.locator('.nsewdrag').bounding_box()
 before=page.locator('.js-plotly-plot').evaluate('(el)=>el._fullLayout.xaxis.range')
 page.mouse.move(box['x']+box['width']*.2,box['y']+box['height']*.3);page.mouse.down()
 page.mouse.move(box['x']+box['width']*.65,box['y']+box['height']*.75,steps=10);page.mouse.up();page.wait_for_timeout(400)
 after=page.locator('.js-plotly-plot').evaluate('(el)=>el._fullLayout.xaxis.range')
 assert after[1]-after[0]<before[1]-before[0]
 page.locator('.nsewdrag').dblclick();page.wait_for_timeout(400)
def capture(page,name):
 page.set_viewport_size({'width':1440,'height':1650})
 page.locator('[data-testid="stMain"]').evaluate('(el)=>el.scrollTop=0')
 page.mouse.move(1,1)
 page.wait_for_timeout(3200)
 page.screenshot(path=str(ROOT/'assets'/name),full_page=True)
 page.set_viewport_size({'width':1440,'height':1200})
with sync_playwright() as p:
 b=p.chromium.launch(headless=True)
 page=b.new_page(viewport={'width':1440,'height':1200},device_scale_factor=1)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(BASE)
 page.get_by_role('heading',name='Inspect data. Preserve your choices.').wait_for()
 page.get_by_role('link',name='Open Light Curve Explorer',exact=True).click()
 page.get_by_role('heading',name='X-ray Light Curve Explorer',exact=True).wait_for()
 page.locator('.js-plotly-plot').wait_for()
 enter(page,'Start time (s)',2000);enter(page,'End time (s)',4000)
 zoom(page)
 rows=list(csv.DictReader(read_download(page,'Download plotted rows · CSV').splitlines()))
 assert len(rows)==21 and float(rows[0]['time'])==2000 and float(rows[-1]['time'])==4000
 assert all(r['data_kind']=='synthetic' for r in rows)
 summary=json.loads(read_download(page,'Download run summary · JSON'))
 assert summary['rows']['selected']==21 and summary['units']['rate_error']=='count/s'
 capture(page,'lightcurve-preview.png')
 enter(page,'Start time (s)',5000)
 page.get_by_text('Time interval must be finite, with start ≤ end.').wait_for()
 page.get_by_text('Upload CSV',exact=True).click()
 page.locator('input[type=file]').set_input_files(ROOT/'lightcurve/data/invalid_example.csv')
 page.get_by_text('Select both units to review this upload.').wait_for()
 choose(page,'Time unit (required)','s');choose(page,'Rate unit (required)','count/s')
 page.get_by_text('6 records excluded.',exact=False).wait_for()
 assert json.loads(read_download(page,'Download run summary · JSON'))['rows']['retained']==2
 page.get_by_text('Validation audit · every input record',exact=True).click()
 audit=list(csv.DictReader(read_download(page,'Download validation audit').splitlines()))
 assert len(audit)==8 and 'duplicate' in audit[4]['reason']
 # Fresh session: navigation to optical; origin is labelled synthetic, never measured.
 page.goto(BASE+'/optical')
 page.get_by_role('heading',name='Optical Spectrum Explorer',exact=True).wait_for()
 page.locator('.js-plotly-plot').wait_for()
 enter(page,'Start wavelength (Angstrom)',4980);enter(page,'End wavelength (Angstrom)',5020)
 zoom(page)
 rows=list(csv.DictReader(read_download(page,'Download selected samples · CSV').splitlines()))
 assert len(rows)==81 and float(rows[0]['wavelength'])==4980 and float(rows[-1]['wavelength'])==5020
 summary=json.loads(read_download(page,'Download spectrum summary · JSON'))
 assert abs(summary['centroid']['value']-5000)<1e-8 and summary['centroid']['continuum']==1e-16
 assert summary['data_kind']=='synthetic' and summary['adapter']=='optical_csv_v1'
 capture(page,'optical-preview.png')
 enter(page,'Constant continuum (flux units)',1e-14)
 page.get_by_text('Centroid unavailable for this window and continuum.').wait_for()
 assert json.loads(read_download(page,'Download spectrum summary · JSON'))['centroid']['value'] is None
 page.get_by_text('Upload CSV',exact=True).click()
 page.locator('input[type=file]').set_input_files(ROOT/'optical/data/invalid_spectrum.csv')
 page.get_by_text('Declare units, wavelength convention and data origin to review this upload.').wait_for()
 choose(page,'Wavelength unit (required)','nm');choose(page,'Flux unit (required)','relative flux (dimensionless)')
 choose(page,'Wavelength convention (required)','unspecified');choose(page,'Data origin (required)','model (user-declared)')
 page.get_by_text('7 samples excluded;',exact=False).wait_for()
 summary=json.loads(read_download(page,'Download spectrum summary · JSON'))
 assert summary['rows']['retained']==2 and summary['data_kind']=='model (user-declared)'
 page.get_by_text('Validation audit · every input sample',exact=True).click()
 audit=list(csv.DictReader(read_download(page,'Download validation audit').splitlines()))
 assert len(audit)==9 and 'duplicate' in audit[4]['reason']
 # Optional uncertainty adapter path.
 page.locator('input[type=file]').set_input_files({'name':'no_errors.csv','mimeType':'text/csv','buffer':b'wavelength,flux\n4999,1\n5000,2\n5001,1\n'})
 page.get_by_text('No flux_error column: no uncertainty bars are available.').wait_for()
 assert json.loads(read_download(page,'Download spectrum summary · JSON'))['units']['flux_error'] is None
 page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(500)
 assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth')
 assert not errors,errors
 assert page.locator('[data-testid="stException"]').count()==0
 b.close()
 print('PASS: toolkit navigation, both synthetic workflows, zoom, exact CSV/JSON exports, invalid input/units gates/audits, continuum withholding, model labels, optional uncertainties, mobile width, no page exceptions.')
