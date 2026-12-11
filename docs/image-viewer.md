# FITS Image Viewer — adapter `fits_image_v1`, v0.4.0

The static image workspace runs entirely in a browser. Use the [public workbench](https://karthikab7.github.io/kalinova-astronomy-toolkit/) or serve the repository root with `python3 -m http.server 8004 --bind 127.0.0.1`, then open `http://127.0.0.1:8004/image.html`. No Node build, model/API key or backend is required. `streamlit run app.py` also includes an offline wrapper using the exact same calculation and rendering code, with embedded synthetic examples.

## Two-minute walkthrough

1. Choose **Synthetic optical**, then **Load example**. Pan with drag, zoom with the wheel or buttons, and return with **Fit to view**. Try Asinh/Linear/Log/Square root and different colormaps.
2. Move over the canvas or use the numeric pixel probe. Values refer to the original scaled FITS array, not the display stretch. Check the selected HDU, BUNIT and celestial frame in the collapsible panel.
3. Add a circle or box by dragging in the selected pointer mode, or enter its pixel coordinates and dimensions in the panel. Review finite/invalid counts, sum, mean, median, minimum/maximum and population standard deviation.
4. Export all regions and statistics as toolkit JSON. Show the filename, SHA-256, HDU, indexing convention, display settings and mask definitions.
5. Load **Synthetic X-ray** and switch between **COUNTS** and **EXPOSURE** image extensions. Units change from count to s; this is image-array inspection, not exposure correction or event extraction.

Keyboard: native labelled form controls and buttons; canvas arrows pan, +/− zoom, F fits, Shift+arrows move the pixel probe. Numeric fields provide the complete region workflow without pointer drawing. Touch pointers can pan/draw; zoom buttons do not require gestures. Metadata can be collapsed. A full screen-reader audit has not been completed.

## Supported FITS subset

Uncompressed primary and IMAGE-extension HDUs with exactly two non-empty axes. Big-endian BITPIX **8, 16, 32, −32, −64**. BSCALE and BZERO are applied to the decoded values; integer BLANK and floating non-finite values are handled as invalid pixels. HDUs are identified by their 0-based file index and EXTNAME/type; unsupported HDUs are listed with a reason and cannot be selected. The selected image HDU supplies its own header; primary-header WCS is not silently inherited.

Limits: **2 GiB file, 64 HDUs, 10,000 header cards per HDU, 1 GiB of image data and 268,435,456 pixels (16384 × 16384) per selected image**.

**Large-file mode.** Headers are scanned block by block and only the selected HDU's bytes are read, so the whole file is never held in memory. Images above 4,194,304 pixels (2048 × 2048) are shown as an N × N binned preview (N = ceil(√(pixels / 4,194,304)); each display pixel is the mean of the finite full-resolution pixels in its block). The preview changes the display only: pixel readout, region statistics and JSON export always use the full-resolution values, and the export records `display_preview` with the bin factor. A single region may cover at most 16,777,216 image pixels. Files above 32 MiB are hashed incrementally in the page; export waits until the SHA-256 is complete. Practical limits depend on the browser's memory. Files must contain standard complete 2880-byte blocks. A failed import leaves the previous valid image visible with an explicit message. Display controls and exports use the last valid display limits. The raw input SHA-256 identifies the original bytes; no file is sent to a server or stored remotely by the viewer.

Not supported: gzip/tiled compression, random groups, BITPIX=64 integer decoding, binary/ASCII table data, event lists, cubes, alternate/lookup WCS or specialised mission products. CHECKSUM/DATASUM are not validated; SHA-256 is an identity check, not scientific validation. BUNIT is displayed verbatim, or as unspecified when absent; no unit conversion or instrument calibration is inferred.

Band support is defined by tested data format, not by a telescope name: synthetic **optical ADU** and **X-ray count/exposure** image arrays have been tested. This does not establish support for arbitrary optical CCD products, Chandra event tables, XMM mosaics, gamma-ray maps or radio image cubes. Those need new fixtures and adapters.

## Pixel indexing and display

Array element `[row, column]` is shown at **X=column, Y=row**, both **zero-based integer pixel centres**. Row zero is at the bottom, consistent with a lower-origin astronomical image display. The first pixel footprint is from −0.5 to +0.5 on each axis. Cursor readout rounds to the nearest centre and labels out-of-footprint positions. No image resampling is used for calculations. The canvas scales nearest-neighbour pixels for viewing.

Linear display clips `(value − low)/(high − low)` to [0,1]. Square-root, `asinh(10t)/asinh(10)` and `log(1+1000t)/log(1001)` act on this clipped display value only; they do not change raw values or statistics. Auto limits use sampled 1st/99.5th percentiles, up to approximately 100,000 regularly sampled pixels; they are a viewing heuristic. Non-finite pixels appear purple, not zero. Inferno/Viridis use five interpolated colour stops; grayscale is linear in displayed intensity.

## Celestial WCS subset

Sky readout requires undistorted **RA---TAN / DEC--TAN**, degree units, finite CRPIX/CRVAL and a nonsingular CD matrix or PC+CDELT. Zero-based array coordinates become FITS 1-based coordinates before the linear matrix and inverse tangent-plane projection. Rotated CD and PC matrices are supported and tested.

Frames: ICRS, or FK5 with J2000 equinox. If RADESYS and EQUINOX are both absent, the UI explicitly labels the FITS ICRS default assumption. An EQUINOX without RADESYS is treated as FK5 and only 2000 is accepted. There is no frame transformation. Exact-pole reference declinations and non-default native-pole rotations are rejected (only LONPOLE=180 and LATPOLE=90, when present). Missing/unsupported/distorted/legacy-CROTA WCS disables the sky readout and explains why; pixel inspection remains available. These checks cover a deliberate subset, not a complete WCS validity proof. Small numerical agreement with Astropy on fixtures does not establish astrometric accuracy of an uploaded image.

## Region definitions and statistics

Regions are in **zero-based image pixel coordinates**, not sky coordinates. Circle centre `(x,y)` and radius are in pixels; a pixel is included when its centre has distance `<= radius`. Axis-aligned boxes have centre `(x,y)`, full width and full height in pixels, including centres with `abs(dx) <= width/2` and `abs(dy) <= height/2`. Boundaries are inclusive; no fractional-pixel aperture weights. Shapes extending outside the image use only existing pixel centres and are flagged as clipped. Regions are cleared on file/HDU changes to avoid coordinate ambiguity.

`pixels` counts selected centres; `finite` counts valid values; `nonfinite` counts excluded NaN/BLANK/infinite values. Statistics use only finite, BSCALE/BZERO-adjusted values. Standard deviation is the population value (ddof=0); it is **not** an uncertainty in the mean. Empty/all-invalid regions have null statistics, not a zero measurement. JSON export includes every region and its values, units, HDU, input hash, WCS/header fields used and display settings. It is **not DS9 region interchange** and does not contain the uploaded image.

These are raw array summaries: no background subtraction, PSF weighting, source detection, aperture correction or exposure correction. A sum of surface-brightness values is not integrated flux; pixel solid angle would be required. No physical inference is claimed.

## Independent verification and data provenance

`images/generate_fixtures.py` creates all bundled FITS data using Astropy; these are invented fields, not real source positions, catalogues or observations. Fixed random seed for synthetic counts. Files and screenshots are reusable under the repository MIT license. No private research data enter any fixture.

- Known 4×3 array: rows `[0,1,2,3]`, `[4,NaN,6,7]`, `[8,9,10,11]`.
- Circle `(1,1), r=1`: 5 centres, 4 finite, sum **20**, mean/median **5**, population standard deviation **sqrt(8.5)**.
- Box `(1,1), width=2, height=2`: 9 centres, 8 finite, sum **40**, mean **5**.
- WCS reference pixel at zero-based `(1,1)` is analytically **RA=150°, Dec=2°**. Off-reference rotated-WCS values for both band examples are compared with Astropy `all_pix2world` to <1e−9 deg.
- All five supported BITPIX types have valid-value and truncated-input checks. Scaling/BLANK, no-WCS, bad bytes, cubes, clipping and empty masks have separate checks.

Run `npm test` (Node 20+) for the calculation tests, including large-file mode (`tests/large.test.mjs`). Run `python3 tests/image_browser_check.py` with Playwright/Chromium and the static server running for actual input, cursor, region, export, keyboard and mobile checks, and `python3 tests/large_browser_check.py` for a >32 MiB upload checked against NumPy. Developer-only fixture regeneration needs NumPy/Astropy; neither is a browser runtime dependency. Existing Python explorer tests remain separate.

## Official documentation consulted

[FITS 4.0 standard and references](https://fits.gsfc.nasa.gov/fits_standard.html), [Astropy FITS handling](https://docs.astropy.org/en/stable/io/fits/), [Astropy WCS](https://docs.astropy.org/en/stable/wcs/). The browser uses its own bounded parser and TAN projection; it does not claim the full coverage of Astropy or DS9.

## Pilot idea and next image milestones

A first group pilot can validate one approved image-product format and unit convention against its reference viewer, then deliver documented masks/statistics exports and installation guidance. Overlays, source catalogues, DS9 interchange, aligned multiband data, cubes and mission-specific products remain separate milestones. No extraction/fitting is included.
