# Package architecture

## Scope and sequence

Task 12A delivers an installable development scaffold and a porting assessment. The analysis implementation remains in the Tasks 0–11 reference archive. Task 12B should port in dependency order, with regression comparisons before each new stage is consumed downstream. An archive-level wrapper would reproduce the workstation’s path assumptions. A rewrite would discard the validated behavior. The selected approach is to extract the archived computational kernels and make their dependencies explicit at the stage boundaries.

```mermaid
flowchart LR
    I[Import] --> Q[Raw QC]
    Q --> D[Native detection]
    D --> T[Identity proposals]
    T --> R[Review and apply decisions]
    R --> G[Local CH4 registration]
    G --> C[Matched lag calibration]
    C --> M[Quantification]
    M --> V[Review media and figures]
    V --> P[Report and manifest]
```

| Planned module | Contract | Archived entry points |
|---|---|---|
| io.metadata, io.images, io.timestamps, io.fiji | Validate axes and stored indices. Read individual planes. Preserve native times, calibration and source checksums. | Task 0 OirMetadata, Task 1A ValidateOir and InspectOirTemporalQuality, Task 2 native_times, Task 5 cross_movie_registration_pilot.native |
| qc.raw, detection.log | Native-intensity QC and TrackMate LoG detections with explicit radius/response settings. | Task 1A ValidateOir; Tasks 4 and 9A Uc01TrackMateDetection and EnumerateNativeCH2 |
| segmentation, tracking.identity, review | Exclusion masks, footprint estimates, adjacent associations, separate review decisions and accepted segments. | Task 2 foreground; Task 4 footprint; Task 9A enumerate_tracks.associate and summarize_enumeration.cohorts |
| registration.local, registration.validation | Map reference positions into native pixels. Preserve held-out coverage, residuals, transform direction and failure reasons. | Tasks 2–3 motion pilot and full registration; Task 9B pair_matches, choose_models, compose, window |
| uncertainty, displacement, metrics | Match controls by lag and support. Keep diagnostics, calibrated results and biological claims separate. Apply trajectory-specific gates. | Tasks 5–6 control generation and block sensitivity; Task 9B calibration and review_9b_flags.qc_result |
| morphology, visualization | Extract shape and native intensity proxies. Draw fixed references, gaps, scale bars and uncertainty. | Task 4 footprint; Task 9B weighted_centers; Task 10 native_morphology and render_person |
| reporting, batch, provenance | Run configured stages using comparable output contracts. Keep experiment/movie/animal IDs distinct. | Task 10 summaries; Task 11 extend_task11 and combine_task11 |

The first implemented API is `ProjectConfig`. The future `EosMotility` project class should expose one method per stage. It should return Pandas DataFrames backed by the manifest’s published CSVs and store image planes and transform arrays separately. CLI, notebooks, batches and SLURM should call the same stage functions. Branches such as morphology depend on reviewed native coordinates and can execute without successful movement calibration.

## Checkpoint and execution design for Task 12B

- Give stages explicit contracts and dependencies. Review acknowledgement is intentional and remains a separate artifact.
- Fingerprint the input content, resolved subset of configuration, upstream artifact hashes, output schema version, source revision and runtime versions. After review edits, invalidate only consuming stages. An output file’s existence alone does not qualify it for resume.
- Stage outputs in a project-controlled directory, validate them, then publish a completion record atomically. Keep failed attempts distinguishable. A resumed or forced run must protect completed artifacts and concurrent execution.
- Use one output root per movie in batch and one process allocation per SLURM array task. Bound Java, OpenCV, BLAS, FFmpeg and process-pool threads by the requested allocation. Use plane-wise TIFF access and disk-backed arrays for large fields. Store caches and temporary files in the analysis root or explicitly allocated scratch.
- Expose explicit statuses for optional tool probes. Packaging or dependency discovery is not a functional Linux smoke test.
- Registration eligibility requires independently evaluated tissue evidence. Keep coordinate origins, epochs, and reference-to-native axis conventions in the schema. Preserve low displacement and unresolved steps without assigning biological zero.

See the [full per-script mapping](SCRIPT_TO_MODULE_MAPPING.csv) and [test plan](REGRESSION_TEST_PLAN.md).
