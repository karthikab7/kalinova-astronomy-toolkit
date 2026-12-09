# Kalinova Astronomy Toolkit

Small local tools for research groups to inspect existing data, preserve selections and evaluate a scoped software pilot. By K. Balasubramaniam / Kalinova Pvt Ltd, Bengaluru.

**Release v0.2.0: Light Curve Explorer + Optical Spectrum Explorer (Phases 1 and 2A).** All examples are synthetic. The interactive tools need a local Python server; the website screenshots are previews. No hosted app URL is configured. No API key, ChatGPT account or cloud data service is required.

## Quick start

Python 3.11 or later:

```bash
git clone https://github.com/karthikab7/kalinova-astronomy-toolkit.git
cd kalinova-astronomy-toolkit
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py --server.address 127.0.0.1
```

Open **http://127.0.0.1:8501** and choose a tool from the home page/sidebar. On Windows, replace `.venv/bin/python` with `.venv\Scripts\python.exe`. Stop with Ctrl+C. Installation needs internet; inspection does not. Launch from the repository root to load the local-only server/telemetry settings.

Each tool can also run separately from this repository root:

```bash
.venv/bin/python -m streamlit run lightcurve/app.py --server.address 127.0.0.1
.venv/bin/python -m streamlit run optical/app.py --server.address 127.0.0.1
```

Run one at a time on the default port, or add `--server.port 8502` to the second. Keep original input files alongside exported bundles; SHA-256 identifies their bytes but does not recover them. App code keeps uploads in the local session and does not save them to disk. No authentication or multi-user production deployment is provided.

## Light Curve Explorer

![Synthetic light curve preview](assets/lightcurve-preview.png)

Validate `time,rate,rate_error` CSV columns, declare units, review rejected rows, inspect supplied uncertainty bars, zoom, select an inclusive time interval and export the exact plotted rows. JSON carries filename, units, bounds, row counts and hashes. ZIP adds a validation audit for every input record.

```csv
time,rate,rate_error
0,0.8,0.06
100,0.9,0.07
```

Uploads require a time unit (`s`, `ks`, `day`) and a rate unit (`count/s`, `count/ks`). Error uses the same rate unit. No conversions. Missing/nonnumeric/non-finite values, negative errors and every duplicate timestamp occurrence are excluded and explained. Negative rates and zero errors are retained for inspection. [Example CSV](lightcurve/data/synthetic_lightcurve.csv) · [Invalid fixture](lightcurve/data/invalid_example.csv) · [Methods](docs/methods.md#light-curve-lightcurve_csv_v1).

**Two-minute walkthrough:** Open the synthetic example, show the declared units and error bars, enter start **2000** and end **4000** s, and verify **21** plotted/exported records. Drag zoom and double-click reset; the interval fields still govern export. Download CSV and JSON or the audit ZIP. Upload the invalid fixture, declare units, and review six excluded records and two valid records. Switch back to the example for the next visitor.

## Optical Spectrum Explorer

![Synthetic optical spectrum preview](assets/optical-preview.png)

Adapter **`optical_csv_v1`** accepts `wavelength,flux` and optional `flux_error`. It requires explicit units and air/vacuum convention for uploads, and distinguishes user-declared measured spectra from supplied models. It never guesses a model or residual column. Plot/zoom, choose an inclusive window, export its samples/metadata, and review an emission-line centroid above a supplied constant continuum.

```csv
wavelength,flux,flux_error
4999,2e-16,1e-17
5000,4e-16,1e-17
5001,2e-16,1e-17
```

Required wavelength units: `Angstrom` or `nm`. Flux options: F_lambda in `erg / (s cm2 Angstrom)` or `W / (m2 nm)`, or dimensionless relative flux. Units are declared without conversion. The uncertainty column can be absent; if present, missing or invalid uncertainties reject that sample. Wavelengths must be positive; invalid values and all duplicate wavelengths are excluded and audited. [Example CSV](optical/data/synthetic_spectrum.csv) · [Invalid fixture](optical/data/invalid_spectrum.csv) · [Format and centroid method](docs/methods.md#optical-spectrum-optical_csv_v1).

**Two-minute walkthrough:** Open the synthetic Gaussian example. Select **4980–5020 Angstrom**, leave the continuum at **1e-16**, and check **81** samples and centroid **5000 Angstrom**, independently expected by symmetry. Zoom, then download samples and summary. Set continuum to **1e-14**: the emission centroid is withheld because no positive excess remains. Restore the example or upload your approved table with declared metadata.

The centroid uses trapezoidal sampled moments with signed continuum-subtracted flux, including irregular wavelength spacing. It does not fit the continuum or estimate centroid uncertainty, significance, redshift or physical line identity. Blends, continuum errors/slopes, absorption, gaps, noisy cancellation and truncated windows can make it unreliable. Supplied errors are displayed, not used as centroid weights. See [the exact formula and warnings](docs/methods.md#emission-line-centroid).

## Verification and reuse

```bash
.venv/bin/python -m unittest discover -s tests -v
```

Core tests include exact exported counts/bounds/hashes, bad inputs, duplicate policy, a symmetric Gaussian reference centroid and a hand-calculated irregular-grid centroid. Streamlit smoke tests exercise both default examples. `tests/browser_check.py` additionally exercises actual uploads/downloads, zoom, units gates and failure cases; it needs Playwright/Chromium as developer tools and a running toolkit on port 8502 (`TOOLKIT_URL` overrides the URL). They are not runtime dependencies. See [verification record](docs/verification.md).

[Data sources and reuse](docs/data-sources.md) · [MIT license](LICENSE) · [Release notes](CHANGELOG.md).

## Pilot and scope

A first paid pilot can adapt **one group's agreed table format**, preserve their unit/time/coordinate conventions and add batch manifests, with exported record IDs and numeric outputs checked against independent reference fixtures. Deliverables: local installation, source, documented schema/methods, acceptance tests and handover. A science reviewer approves the conventions; the tool does not establish a physical result.

This release does not support telescope FITS/PHA ingestion, GTIs, timing conversion, automated fitting, variability inference, X-ray spectra, gamma-ray SEDs or FITS images. **Next milestone: Phase 2B, an explicit X-ray spectrum review adapter.** See the [ranked backlog](docs/backlog.md). Later milestones ship separately when verified.

[Kalinova](https://karthikab7.github.io/kalinova/#astronomy-toolkit) · [K. Balasubramaniam's research site](https://karthikab7.github.io/#astronomy-toolkit).
