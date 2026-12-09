"""Deterministic illustrative data. No observations or private research inputs."""
import csv
import math
from pathlib import Path
with Path(__file__).with_name('synthetic_lightcurve.csv').open('w', newline='') as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(['time','rate','rate_error'])
    for i in range(121):
        t = i * 100
        rate = 0.8 + 0.12*math.sin(i/7) + 0.45*math.exp(-((i-65)/8)**2) + 0.025*math.sin(i*2.3)
        w.writerow([t,round(rate,6),round(0.05+0.008*(1+math.cos(i/9)),6)])
