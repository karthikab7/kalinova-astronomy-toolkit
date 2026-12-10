# Release notes

## v0.4.0 — 2026-12-10

- Large-file mode for the FITS viewer: files up to 2 GiB (was 32 MiB) and images up to 16384 × 16384 pixels (was 2048 × 2048).
- Headers are scanned in blocks and only the selected HDU is read; big images get a binned display preview while pixel readout, region statistics and export use full-resolution values.
- Incremental in-page SHA-256 for large inputs; export records the display binning.
- New tests: blob parser agrees with the in-memory parser on all fixtures; large float and scaled-integer images; region statistics checked against brute force and NumPy; >32 MiB browser upload.

## v0.3.0 — 2026-12-09

- Add a public, responsive browser workbench with a primary example action and explicit support matrix.
- Add a bounded 2D FITS image adapter, image HDU selection, pan/zoom, display controls, pixel and supported TAN-WCS readout.
- Add circle/box raw pixel statistics and toolkit JSON export with units, indexing and provenance.
- Verify synthetic optical/X-ray examples and known pixel/region/WCS fixtures against Astropy and hand calculations.
- Preserve both local Python explorers and add an offline image wrapper.
- Keep extraction, calibrated photometry, overlays, cubes, DS9 interchange and later analysis milestones outside this release.


## v0.2.0 — 2026-12-09

First public toolkit release, completing Phases 1 and 2A.

- Release the local X-ray Light Curve Explorer with explicit CSV validation, units, interval selections and provenance exports.
- Add toolkit navigation and a separately runnable optical CSV Spectrum Explorer.
- Add a constant-continuum emission-line centroid with sampling-aware quadrature and documented reliability limits.
- Include synthetic inputs, record-level audits, screenshots, methods, two-minute walkthroughs and independent numeric tests.
- Keep data/model origin explicit; no residual guessing, automated fitting or physical inference.

X-ray spectra (2B), gamma-ray SEDs (2C) and FITS images are not part of this release.

The GitHub OAuth login could publish code but not create Actions workflows. The proposed CI workflow is provided as a template; this release was validated locally.
