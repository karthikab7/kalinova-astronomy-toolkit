# Formats and methods — v0.2.0

## Light curve: `lightcurve_csv_v1`

UTF-8 CSV with exact headers `time,rate,rate_error`. Optional BOM accepted. All three columns must contain finite numeric values. Negative uncertainties are excluded; zero errors and negative background-subtracted rates are retained for inspection. All occurrences of duplicate finite numeric timestamps are excluded. Retained records are sorted. No averaging, interpolation, rebinning or statistical inference is performed. Row IDs refer to 1-based CSV data records after the header, not physical lines when quoted fields contain newlines.

Required upload declarations: time (`s`, `ks`, `day`) and rate (`count/s`, `count/ks`). Error uses the rate unit. These are declarations only: no unit, epoch, time-system, barycentric, exposure or background conversion. Additional columns are ignored. Keep the original file with the output: hashes identify original bytes but cannot recover them.

The interval is inclusive, based on sample coordinates. The plot and CSV contain the same validated records. Drag zoom changes only the displayed axis range, never the exported selection. A run summary records requested bounds, units, counts and SHA-256 of inputs/outputs. The ZIP adds an audit of every record. Formula-like text cells are escaped for spreadsheet inspection; numeric values are preserved as numbers.

## Optical spectrum: `optical_csv_v1`

An explicit, deliberately small table format for this toolkit, not a claim of a telescope-native, FITS, ECSV, VOTable or generic astronomical-table reader. Columns are `wavelength,flux` plus optional `flux_error`. Wavelengths must be finite and positive. Fluxes can be negative. If `flux_error` exists, every retained sample must have a finite, non-negative value. Missing uncertainty columns mean no supplied errors; a present but blank error is invalid. No confidence level is inferred. Errors are plotted symmetrically but are not used as centroid weights.

The same invalid-row/duplicate/sorting rules apply, using wavelength rather than time. UTF-8 CSV; 5 MiB and 100,000 data-record limits for either adapter. Malformed encoding/schema/CSV stops import with feedback. Additional columns are not propagated: `model` or `residual` columns are never guessed or interpreted. Plotted lines connect retained samples for visual guidance and can bridge gaps; no samples are interpolated or added to export.

CSV has no embedded unit metadata. Required declarations are wavelength (`Angstrom`, `nm`), flux (`erg / (s cm2 Angstrom)`, `W / (m2 nm)`, or dimensionless relative flux), air/vacuum convention (`vacuum`, `air`, `unspecified`) and origin (measured spectrum or model, both user-declared). Examples are separately labelled synthetic. Physical flux options describe F_lambda, not F_nu, lambda F_lambda or integrated line flux. No unit conversion occurs, including between air/vacuum or rest/observed coordinates. The selected window's bounds, units, convention, origin, input hash, record IDs and measurement assumptions travel with exports. There is no residual view in this release.

### Emission-line centroid

Choose a window and supply a constant continuum C in the declared flux unit. For retained, strictly increasing wavelengths lambda_i and flux samples f_i, define:

- g_i = f_i − C, keeping signed excesses rather than clipping.
- Endpoint widths w_0 = (lambda_1−lambda_0)/2 and w_n = (lambda_n−lambda_(n−1))/2.
- Interior widths w_i = (lambda_(i+1)−lambda_(i−1))/2.
- Centroid = sum(lambda_i g_i w_i) / sum(g_i w_i).

This is trapezoidal nodal quadrature of the sampled zeroth and first moments; no fitting, bin-edge reconstruction or interpolated window endpoints. It accounts for unequal wavelength sampling via widths and is a numerical approximation for sparsely sampled profiles. Core implementation scales the excess and calculates the first moment about the first wavelength for numerical stability. At least three distinct samples and a stable positive integrated excess are required. Values outside the sampled window are withheld. A net absorption feature is not supported as an emission-line measurement.

Review warnings flag signed negative excesses, gaps over three times the median spacing, edge excess over 10% of the peak, excluded input samples, unspecified air/vacuum convention, and model origin. These are documented inspection heuristics, not calibrated quality or significance criteria. A blend, continuum slope/error, noise, sampling gaps, truncated line, absorption or instrumental broadening can invalidate interpretation even without a warning. No centroid uncertainty, line identification, redshift, detection significance or physical inference is claimed. The chosen C is a supplied baseline, not a fitted continuum or fit-residual product.

Synthetic fixture: a noiseless Gaussian with centre 5000 Angstrom and sigma 4 Angstrom, amplitude 3e-16 above constant continuum 1e-16 erg/(s cm2 Angstrom), with illustrative error bars 1e-17 (not noise realisations). Grid: 4900–5100 Angstrom in 0.5 Angstrom steps. Symmetry independently fixes the centroid at 5000 for the symmetric 4980–5020 window, with 81 samples. The synthetic light curve has 121 samples with 100 s spacing, yielding 21 records in [2000,4000] s. A separate hand-calculated irregular-grid test verifies the optical quadrature weights.

## Documentation consulted before implementation

- [Astropy text tables](https://docs.astropy.org/en/stable/io/ascii/index.html): astronomical tables have explicit readers; this release uses its own named CSV contract rather than format guessing.
- [Astropy units and quantities](https://docs.astropy.org/en/stable/units/): unit-bearing quantities and physical distinctions inform the declarations; Astropy is not required at runtime here.
- [Specutils analysis](https://docs.astropy.org/projects/specutils/en/stable/analysis.html): direct spectral measurements require explicit continuum assumptions. This toolkit implements the formula above; it does not call or claim parity with Specutils.

## Scope boundary

These table adapters remain inspection-only in v0.3.0. FITS image inspection is separately documented in [image-viewer.md](image-viewer.md); it does not add FITS light-curve or spectrum import, response mapping, extraction or fitting. Each next adapter needs documentation, a reusable example and independent unit/output checks before release.
