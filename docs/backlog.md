# Release checkpoints and research-tool backlog

v0.3.0 completes the modern home and first browser FITS Image Viewer, including circle/box pixel statistics. The current work order supersedes the earlier milestone ordering. Stop after this image release.

1. **Next: light-curve analysis.** Preserve CSV inspection; add one documented FITS light-curve adapter with time system, epoch, uncertainty and exposure/GTI metadata. Validate binning, weighted mean and constant-rate test under a justified error model. Event extraction is a separate mission adapter.
2. **Lomb–Scargle, separate milestone.** Explicit frequency range and sampling limits, synthetic signal recovery; candidate period is not a significance claim.
3. **Optical measurements.** One verified FITS table, continuum windows, integrated flux and equivalent width with signs/uncertainty/failure conditions. 2D spectrum extraction separately requires trace, background and dispersion validation.
4. **X-ray spectrum review.** Explicit data/model/residual table, then validated PHA/response/background handling. Mission-specific extraction should use established mission software, chosen from the public X-ray workflow; no script wraps an unvalidated command as a successful science result. Fitting needs its own validated backend/reference.
5. **Gamma-ray points and broadband SED.** Preserve energy bins, flux definitions and limits. Common-convention conversions require full metadata; mixed epochs flagged. Event likelihood, corrections and fitting are separate.
6. **Later image milestones.** DS9 interchange, aligned multiband/catalogue overlays, cubes and specialised products each need their own format references and fixtures. No extra band is listed from filename alone.

Research-derived backlog ranked after these milestones (product judgment, not a measured demand ranking):

| Rank | Tool / intended group | Manual task | Short pilot deliverable |
| --- | --- | --- | --- |
| 1 | Fit-quality review for AGN spectroscopy groups | Reconcile XSPEC summary files, parameter limits, profile behaviour and review flags | One agreed summary schema, reviewer-approved flag definitions, repeatable audit exports compared with independently reviewed runs. No claim that flags establish spin. |
| 2 | Catalogue cross-matching for X-ray survey teams | Reconcile positional candidates, uncertainty radii and ambiguous counterparts | One coordinate/epoch-aware adapter, documented spherical matching rule and all candidates, explicit ambiguity decisions, independently checked match table. |
| 3 | Observation/run coverage tracker for multi-mission groups | Reconcile observations, processing status, versions and output paths | One pipeline's immutable run manifest, input hashes, instrument coverage and missing-output checks; distinguish completion from scientific acceptance. |
| 4 | Reproducible analysis reports for collaborative science teams | Copy verified values and provenance into review summaries | One report template with traceable inputs, exclusions and deterministic exports validated against the group's reference report. |

Grounding: K. Balasubramaniam's public X-ray research includes [first-author Chandra analysis of NGC 3894](https://arxiv.org/abs/2106.13193), [CGCG 292-057](https://arxiv.org/abs/2006.03717), and [coauthored multiwavelength/NuSTAR work on 4C+74.26](https://arxiv.org/abs/1805.06957). Coauthorship does not establish ownership of every collaborator's method. The tools are separate software demonstrations; they do not reproduce or establish those papers' results. No private analysis file or source identifier is needed to evaluate this release.
