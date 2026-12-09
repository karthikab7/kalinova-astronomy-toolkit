"""Run the default examples through Streamlit's own harness."""
import unittest
from pathlib import Path
from streamlit.testing.v1 import AppTest
ROOT=Path(__file__).resolve().parents[1]
class AppSmokeTests(unittest.TestCase):
 def test_default_pages(self):
  for path in ['lightcurve/app.py','optical/app.py','images/app.py']:
   with self.subTest(path=path):
    app=AppTest.from_file(str(ROOT/path)).run(timeout=30)
    self.assertEqual(len(app.exception),0)
    if path!='images/app.py':self.assertGreater(len(app.metric),0)
