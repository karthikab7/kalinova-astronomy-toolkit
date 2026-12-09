import hashlib, io, json, sys, unittest, zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from lightcurve.core import validate, select, export_run
ROOT=Path(__file__).resolve().parents[1]
class WorkflowTests(unittest.TestCase):
 def test_known_interval_and_bundle(self):
  raw=(ROOT/'lightcurve/data/synthetic_lightcurve.csv').read_bytes()
  rows,audit,s,c,a,j,z=export_run(raw,'synthetic.csv','s','count/s',True,2000,4000)
  self.assertEqual(len(rows),21) # (4000-2000)/100 + 1, independently
  self.assertEqual([rows[0]['time'],rows[-1]['time']],[2000,4000])
  self.assertEqual(s['rows'],dict(input=121,retained=121,excluded=0,selected=21,outside_interval=100))
  self.assertEqual(s['input_sha256'],hashlib.sha256(raw).hexdigest())
  with zipfile.ZipFile(io.BytesIO(z)) as a:
   self.assertEqual(a.read('selected_rows.csv'),c)
   self.assertEqual(json.loads(a.read('run_summary.json'))['data_kind'],'synthetic')
  self.assertIn(b'synthetic',c)
 def test_bad_rows(self):
  rows,audit=validate((ROOT/'lightcurve/data/invalid_example.csv').read_bytes())
  self.assertEqual([r['source_row'] for r in rows],[1,8])
  for n,reason in [(2,'nonnumeric'),(3,'negative'),(4,'missing'),(5,'duplicate'),(6,'duplicate'),(7,'non-finite')]:
   self.assertIn(reason,audit[n-1]['reason'])
 def test_schema_and_empty(self):
  for raw in [b'',b'time,rate\n0,1',b'time,rate,rate_error,time\n0,1,1,0',b'\xff']:
   with self.assertRaises(ValueError): validate(raw)
  self.assertEqual(validate(b'time,rate,rate_error\n')[0],[])
 def test_nonfinite_missing_structure(self):
  rows,audit=validate(b'time,rate,rate_error\nnan,1,1\n0,1,inf\n1,1\n2,1,1,extra\n')
  self.assertEqual(rows,[])
  self.assertTrue(all(r['status']=='excluded' for r in audit))
 def test_duplicate_with_invalid_rate(self):
  rows,audit=validate(b'time,rate,rate_error\n1,bad,1\n1,1,1\n')
  self.assertEqual(rows,[])
  self.assertTrue(all('duplicate' in r['reason'] for r in audit))
 def test_sort_and_intervals(self):
  rows,_=validate(b'time,rate,rate_error\n2,-1,0\n0,1,1\n')
  self.assertEqual([r['source_row'] for r in rows],[2,1])
  self.assertEqual(len(select(rows,2,2)),1)
  self.assertEqual(select(rows,3,4),[])
  for bounds in [(2,1),(float('inf'),2)]:
   with self.assertRaises(ValueError): select(rows,*bounds)
 def test_units_required(self):
  with self.assertRaises(ValueError): export_run(b'time,rate,rate_error\n0,1,1','a.csv','','',False,0,1)
 def test_text_export_escape(self):
  result=export_run(b'time,rate,rate_error\n0,1,1','=unsafe.csv','s','count/s',False,0,1)
  self.assertIn(b"'=unsafe.csv",result[3])
if __name__=='__main__': unittest.main()
