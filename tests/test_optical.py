import csv, io, json, math, unittest, zipfile
from pathlib import Path
from optical.core import validate, select, centroid, export_run
ROOT=Path(__file__).resolve().parents[1]
class OpticalTests(unittest.TestCase):
 def test_gaussian_reference_and_export(self):
  raw=(ROOT/'optical/data/synthetic_spectrum.csv').read_bytes()
  rows,audit,s,data,js,z=export_run(raw,'synthetic_spectrum.csv','Angstrom','erg / (s cm2 Angstrom)','vacuum','synthetic',4980,5020,1e-16)
  self.assertEqual(len(rows),81) # (5020-4980)/0.5 + 1
  self.assertEqual([rows[0]['wavelength'],rows[-1]['wavelength']],[4980,5020])
  # Symmetry about 5000 implies exact centroid independently of code's quadrature.
  self.assertAlmostEqual(s['centroid']['value'],5000,places=10)
  self.assertEqual(s['centroid']['status'],'calculated')
  with zipfile.ZipFile(io.BytesIO(z)) as archive:
   self.assertEqual(archive.read('selected_samples.csv'),data)
   self.assertEqual(json.loads(archive.read('run_summary.json'))['data_kind'],'synthetic')
 def test_irregular_grid_reference(self):
  # Independent hand quadrature: widths 0.5,1.5,1; positive excesses 1,2,1.
  # Weighted numerator relative to 5000: 0+3+3=6, denominator .5+3+1=4.5.
  rows=[dict(wavelength=x,flux=y) for x,y in [(5000,2),(5001,3),(5003,2)]]
  self.assertAlmostEqual(centroid(rows,1)['value'],5000+6/4.5)
 def test_bad_rows(self):
  rows,audit,_=validate((ROOT/'optical/data/invalid_spectrum.csv').read_bytes())
  self.assertEqual([r['source_row'] for r in rows],[1,9])
  for n,reason in [(2,'nonnumeric'),(3,'negative'),(4,'missing'),(5,'duplicate'),(6,'duplicate'),(7,'non-finite'),(8,'positive')]:self.assertIn(reason,audit[n-1]['reason'])
 def test_optional_error_and_sort(self):
  rows,_,cols=validate(b'wavelength,flux\n5001,-1\n5000,2\n')
  self.assertEqual(cols,['wavelength','flux']);self.assertEqual(rows[0]['source_row'],2)
  self.assertEqual(select(rows,5000,5000),rows[:1])
 def test_centroid_withheld(self):
  for values in [[1,1,1],[0,0,0],[0,1,0]]:
   rows=[dict(wavelength=5000+i,flux=v) for i,v in enumerate(values)]
   self.assertIsNone(centroid(rows,1)['value'])
  self.assertIsNone(centroid([],0)['value'])
 def test_truncation_and_negative_warnings(self):
  rows=[dict(wavelength=5000+i,flux=v) for i,v in enumerate([1,3,2])]
  self.assertIn('window edge',' '.join(centroid(rows,0)['warnings']))
  rows=[dict(wavelength=5000+i,flux=v) for i,v in enumerate([-0.1,3,-0.1])]
  self.assertIn('negative',' '.join(centroid(rows,0)['warnings']))
 def test_schema_units_window(self):
  for raw in [b'',b'wavelength,flux,wavelength\n1,1,1',b'flux\n1',b'\xff']:
   with self.assertRaises(ValueError):validate(raw)
  with self.assertRaises(ValueError):select([],2,1)
  with self.assertRaises(ValueError):export_run(b'wavelength,flux\n1,1','x.csv','','','vacuum','synthetic',1,2,0)
 def test_model_metadata_not_observation(self):
  raw=(ROOT/'optical/data/synthetic_spectrum.csv').read_bytes()
  s=export_run(raw,'model.csv','nm','relative flux (dimensionless)','unspecified','model (user-declared)',4980,5020,1e-16)[2]
  self.assertEqual(s['centroid']['status'],'review_required')
  self.assertIsNone(s['centroid']['centroid_uncertainty'])
  self.assertIn('model',' '.join(s['centroid']['warnings']))
