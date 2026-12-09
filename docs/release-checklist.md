# Capability release checklist — v0.3.0

Status vocabulary: **missing**, **placeholder**, **working locally**, **verified live**. A planned label is not an implementation. Initial audit: v0.2.0, no public toolkit app; both Python explorers worked locally. Status below is scoped to the evidence in the final column. Public source availability alone does not mean an interactive workflow is live.

| Capability | Status | Scope and validation gate |
| --- | --- | --- |
| Public toolkit home + Try an example | verified live | Public Pages home and primary example link exercised at desktop/mobile widths |
| Support matrix + navigation | verified live | Links distinguish browser, local Python and planned work |
| 2D uncompressed FITS image upload | verified live | Big-endian primary/IMAGE HDUs; local files stay in browser |
| Image HDU selection | verified live | Synthetic X-ray COUNTS/EXPOSURE; empty/table/cube HDUs unavailable |
| Built-in optical image | verified live | Synthetic ADU field; no mission-product claim |
| Built-in X-ray image | verified live | Synthetic count/exposure arrays; not events or extraction |
| Pan, zoom and fit | verified live | Pointer, buttons, canvas keyboard; browser acceptance check |
| Stretch, limits and colormaps | verified live | Display only; raw values unchanged |
| Pixel cursor/probe | verified live | Zero-based centres; known values checked |
| Celestial WCS/frame readout | verified live | Explicit undistorted TAN/ICRS or FK5 J2000 subset; Astropy comparison |
| Circle region statistics | verified live | Known mask: 5 centres, 4 finite, sum 20 |
| Box region statistics | verified live | Known mask: 9 centres, 8 finite, sum 40 |
| Region JSON + provenance export | verified live | Pixel definitions, HDU, units, SHA-256, finite-value statistics |
| Metadata panel and header fields used | verified live | Selected-HDU summary; panel collapses |
| Image input failure feedback | verified live | Bad bytes/truncation/cubes; previous image explicitly retained |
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
| Toolkit numerical-test CI | placeholder | Workflow template only; OAuth lacks workflow scope |
| Company/personal astronomy cards | verified live | v0.3.0 desktop/mobile links followed into the live viewer; examples loaded |

See [image methods](image-viewer.md), [original table methods](methods.md) and [audit findings](audit-v0.3.0.md). Image measurements are raw pixel summaries. Spectrum viewing and extraction are separate capabilities. No later analysis milestone is implemented in v0.3.0.

## Live release evidence

Verified on 9 December 2026 after Pages built toolkit runtime commit `8cbb29b`, Kalinova `59d9ec8`, personal site `2e7d45a`. The full image-browser acceptance script ran against the public URL: uploads, exact cursor values, WCS, HDUs, pointer/keyboard controls, circle/box JSON exports and invalid inputs passed. Browser navigation from both updated sites reached the same working viewer and home/support matrix. The final checklist/documentation commit does not alter the verified runtime.

- [Workbench](https://karthikab7.github.io/kalinova-astronomy-toolkit/)
- [Image workspace](https://karthikab7.github.io/kalinova-astronomy-toolkit/image.html)
- [Kalinova entry](https://karthikab7.github.io/kalinova/#astronomy-toolkit)
- [Personal entry](https://karthikab7.github.io/#astronomy-toolkit)

The existing Python explorers were exercised locally, including actual downloads, and remain explicitly local. No extraction, light-curve statistical analysis, spectral fit, or SED workflow was made live by publishing the image viewer.
