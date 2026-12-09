"""Synthetic, noiseless Gaussian centred at 5000 Angstrom on a constant continuum."""
import csv, math
from pathlib import Path
with Path(__file__).with_name('synthetic_spectrum.csv').open('w',newline='') as f:
 w=csv.writer(f, lineterminator="\n");w.writerow(['wavelength','flux','flux_error'])
 for i in range(401):
  wavelength=4900+i*0.5
  flux=1e-16+3e-16*math.exp(-0.5*((wavelength-5000)/4)**2)
  w.writerow([wavelength,format(flux,'.16g'),'1e-17'])
