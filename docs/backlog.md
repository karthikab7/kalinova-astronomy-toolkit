# Release checkpoints and research-tool backlog

v0.2.0 completes the Light Curve Explorer release and optical Spectrum Explorer (Phases 1 and 2A). Stop here. Later work should ship one verified milestone at a time, retaining the explicit format-adapter boundary.

1. **Next: X-ray spectrum review (2B).** Start with a documented exported data/model/residual table and a known synthetic or reusable reference. Keep each quantity distinct. PHA support requires independently verified channel/energy mapping, grouping, quality, response and background dependencies; axes stay in channels when energy cannot be justified. No automated fitting or physical inference.
2. **Gamma-ray SED review (2C).** An explicit table of energy bins and the declared flux quantity, errors and upper limits. Upper limits need distinct symbols and documented conventions. Validate plotted values against a reference table. No event-level likelihood analysis.
3. **FITS image inspector, first release.** 2D images, stretch, pan/zoom, pixel coordinates/values and valid WCS sky coordinates. Read FITS/WCS documentation and verify known pixels and WCS fixtures first.
4. **FITS regions, separate release.** Circle/box regions, pixel versus sky coordinates, statistics and export with known fixtures. DS9 import/export and overlays remain later candidates.

Research-derived backlog ranked after these milestones (product judgment, not a measured demand ranking):

| Rank | Tool / intended group | Manual task | Short pilot deliverable |
| --- | --- | --- | --- |
| 1 | Fit-quality review for AGN spectroscopy groups | Reconcile XSPEC summary files, parameter limits, profile behaviour and review flags | One agreed summary schema, reviewer-approved flag definitions, repeatable audit exports compared with independently reviewed runs. No claim that flags establish spin. |
| 2 | Catalogue cross-matching for X-ray survey teams | Reconcile positional candidates, uncertainty radii and ambiguous counterparts | One coordinate/epoch-aware adapter, documented spherical matching rule and all candidates, explicit ambiguity decisions, independently checked match table. |
| 3 | Observation/run coverage tracker for multi-mission groups | Reconcile observations, processing status, versions and output paths | One pipeline's immutable run manifest, input hashes, instrument coverage and missing-output checks; distinguish completion from scientific acceptance. |
| 4 | Reproducible analysis reports for collaborative science teams | Copy verified values and provenance into review summaries | One report template with traceable inputs, exclusions and deterministic exports validated against the group's reference report. |

Grounding: K. Balasubramaniam's public X-ray research includes [first-author Chandra analysis of NGC 3894](https://arxiv.org/abs/2106.13193), [CGCG 292-057](https://arxiv.org/abs/2006.03717), and [coauthored multiwavelength/NuSTAR work on 4C+74.26](https://arxiv.org/abs/1805.06957). Coauthorship does not establish ownership of every collaborator's method. The tools are separate software demonstrations; they do not reproduce or establish those papers' results. No private analysis file or source identifier is needed to evaluate this release.
