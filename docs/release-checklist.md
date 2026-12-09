# Capability release checklist — v0.3.0

Status vocabulary: **missing**, **placeholder**, **working locally**, **verified live**. A planned label is not an implementation. Initial audit: v0.2.0, no public toolkit app; both Python explorers worked locally. Status below is scoped to the evidence in the final column. Public source availability alone does not mean an interactive workflow is live.

| Capability | Status | Scope and validation gate |
| --- | --- | --- |
| Public toolkit home + Try an example | working locally | Responsive static home; final live browser check required after Pages build |
| Support matrix + navigation | working locally | Links distinguish browser, local Python and planned work |
| 2D uncompressed FITS image upload | working locally | Big-endian primary/IMAGE HDUs; local files stay in browser |
| Image HDU selection | working locally | Synthetic X-ray COUNTS/EXPOSURE; empty/table/cube HDUs unavailable |
| Built-in optical image | working locally | Synthetic ADU field; no mission-product claim |
| Built-in X-ray image | working locally | Synthetic count/exposure arrays; not events or extraction |
| Pan, zoom and fit | working locally | Pointer, buttons, canvas keyboard; browser acceptance check |
| Stretch, limits and colormaps | working locally | Display only; raw values unchanged |
| Pixel cursor/probe | working locally | Zero-based centres; known values checked |
| Celestial WCS/frame readout | working locally | Explicit undistorted TAN/ICRS or FK5 J2000 subset; Astropy comparison |
| Circle region statistics | working locally | Known mask: 5 centres, 4 finite, sum 20 |
| Box region statistics | working locally | Known mask: 9 centres, 8 finite, sum 40 |
| Region JSON + provenance export | working locally | Pixel definitions, HDU, units, SHA-256, finite-value statistics |
| Metadata panel and header fields used | working locally | Selected-HDU summary; panel collapses |
| Image input failure feedback | working locally | Bad bytes/truncation/cubes; previous image explicitly retained |
| FITS checksum verification | missing | SHA-256 identifies bytes; FITS CHECKSUM/DATASUM not verified |
| DS9 region import/export | missing | Toolkit JSON is not DS9 interchange |
| Catalogue or aligned multiband overlays | missing | Subsequent image milestone |
| Cubes/specialised mission products | missing | Need new format adapters and fixtures |
| Light-curve CSV inspection/audit | working locally | Existing Streamlit workflow; no public Python backend |
| Light-curve interval export | working locally | Independent 21-row check for 2000–4000 s |
| FITS light-curve adapter | missing | Next work order; verify time/exposure/GTI conventions |
| Time system/reference epoch metadata | missing | CSV unit declaration is not a time-system conversion |
| Documented light-curve binning | missing | Requires exposure and uncertainty rules |
| Weighted mean / constant-rate test | missing | Requires justified uncertainty model |
| Lomb–Scargle candidate periods | missing | Separate milestone with frequency/sampling checks |
| Period significance inference | missing | No significance claim from a candidate period |
| Event-to-light-curve extraction | missing | Mission/exposure/GTI adapter required |
| Optical CSV spectrum inspection | working locally | Existing table; measured/model origins explicit |
| Optical constant-continuum centroid | working locally | Synthetic 5000 Angstrom reference; no significance estimate |
| Optical FITS spectrum adapter | missing | Must validate wavelength convention and units |
| Continuum-window fitting/selection | missing | Constant supplied baseline is not a continuum fit |
| Integrated line flux | missing | Needs uncertainty/continuum validation |
| Equivalent width | missing | Needs sign convention and continuum validation |
| 2D optical spectrum extraction | missing | Needs trace/aperture/background/dispersion adapter |
| X-ray data/model/residual table viewer | missing | New explicit format and reference needed |
| PHA + response/background mapping | missing | No channel-to-energy guessing |
| Mission-specific X-ray extraction | missing | Established software, region/commands/version provenance required |
| Spectral fitting backend | missing | Fit statistic, bounds/convergence and reference result required |
| Gamma-ray binned SED points | missing | Preserve energy bounds, flux type, errors and upper limits |
| Gamma-ray event/likelihood analysis | missing | Separate validated mission workflow |
| Broadband harmonised SED | missing | Metadata-aware conversions, original values, epochs and references required |
| Model overlays / extinction / rest-frame corrections | missing | Separate validation per transformation |
| Toolkit hosted CI | placeholder | Workflow template only; OAuth lacks workflow scope |
| Company/personal astronomy cards | verified live | v0.2.0 links audited initially; final v0.3.0 navigation check pending |

See [image methods](image-viewer.md), [original table methods](methods.md) and [audit findings](audit-v0.3.0.md). Image measurements are raw pixel summaries. Spectrum viewing and extraction are separate capabilities. No later analysis milestone is implemented in v0.3.0.
