# Example provenance and reuse

All bundled inputs are synthetic and created for this toolkit. No observations, catalogue entries, unpublished manuscripts, referee correspondence or collaborator data are included.

| File | Origin | Interpretation |
| --- | --- | --- |
| `lightcurve/data/synthetic_lightcurve.csv` | `generate_example.py` in the same directory | Deterministic sinusoidal baseline and illustrative pulse; not a calibrated telescope simulation. |
| `lightcurve/data/invalid_example.csv` | Hand-written synthetic fixture | Exercises validation only. |
| `optical/data/synthetic_spectrum.csv` | `generate_example.py` in the same directory | Noiseless Gaussian + constant continuum; error values are illustrative, not a noise realisation. |
| `optical/data/invalid_spectrum.csv` | Hand-written synthetic fixture | Exercises validation only. |
| `assets/*-preview.png` | Screenshots of the local tools using bundled synthetic examples | Software previews, not research figures. |

These synthetic fixtures, screenshots and code are distributed under the repository's MIT license. Dependencies retain their own licenses. External documentation links are references, not bundled content. No public observatory dataset is redistributed in v0.2.0.
