# Regression test plan

## Golden archive comparison

Use the external Tasks 0–11 archive in read-only mode. Fixtures, review decisions and expected artifacts stay there. Supply their paths at test runtime. Never include source recordings or private review artifacts in a wheel, source distribution or published repository.

| Movie/cohort | Exact usable count frames | Exact CH2 observations | Exact verified distinct identities |
|---|---:|---:|---:|
| UC01 | 202 | 4,040 | 12 |
| LC01 | 210 | 2,119 | 5 |
| SI01 | 371 | 27,003 | 16 |
| Combined | — | — | 33 |

SI01 excludes T301 and T310 from counts and stops at T373. UC01 excludes partial T203. Validate the native movie and plane checksums, stored axes and channel mapping, timestamp strings, gap IDs, review boundaries, censoring and unavailable metrics exactly. Replay the archived reviews as fixed inputs and report identity-proposal differences before applying them. Match exact integer counts where the reference configuration and downstream eligibility are equivalent.

The main archived UC01 candidate uses UC01-00101 T107–T117 with native elapsed time 30.437 s, apparent displacement about 2.97 µm and expanded tolerance about 2.46 µm. Compare to full precision from the original CSV. Proposed predeclared numerical tolerances for the initial port are 1e-9 µm/px for XY calibration, 0.10 px absolute for matched displacement/held-out residual summaries and 0.10 µm absolute for candidate magnitude and expanded tolerance. Check method, sign, coordinate domain and censoring as separate tests. These limits are engineering comparators, not biological resolution or permission to force matching. If exact counts or tolerance checks fail, retain both results, tool versions and first diverging stage. Reassess thresholds only before inspecting outcomes for a new method/version.

## Test layers

| Layer | Cases and required behavior |
|---|---|
| Task 12A scaffold | Initialize without clobbering; resolve relative config paths; reject missing, unconfirmed or duplicated channels; report discovery without claiming probes. |
| Import and clocks | Axis permutations, singleton Z, rejected volumetric UC02, missing scale or timestamps, nonuniform times and gaps, partial planes, channel confirmation, byte equality and unchanged channel order. |
| Tracking and registration | Appearance ambiguities, merges, missing frames, explicit review decisions; synthetic translation/rotation with known signed displacement; unsupported tissue and held-out vs fitting independence; direct versus composed route, no invented links across reference resets. |
| Measurement | Low/zero-like steps retained, no p95 filtering that biases paths, insufficient controls, separate centroid/tissue error, Å or px mistakenly supplied as µm rejected, unavailable biological metrics represented by the schema's NA and reason code. |
| Rendering and export | H.264 frame counts and synchronized timestamps, stationary tissue-fixed viewport, visible gaps, CSV headers/types, R outputs in PDF/PNG/SVG and eligibility panel for unavailable metrics. |
| Reproducibility and HPC | Reject stale input, parameter, review or software fingerprints. Resume only compatible completed stages. Test interrupted writes, force policy, no duplicate output roots, thread limits and per-job temp paths. Record peak memory and throughput on representative fixture sizes. |

Run scaffold tests locally with `python -m unittest discover -s tests` after installing or setting `PYTHONPATH=src`. For Task 12B use synthetic data first, Windows archive replays second, then a Linux build and end-to-end smoke, with Fiji, TIFF, FFmpeg, R, notebook and SLURM integration exercised separately. Report which platform and test layer actually ran. A successful install or `doctor` discovery is insufficient to declare Linux equivalence.
