# CSV schema specification

This is the proposed package schema (version 1 draft). The [archived CSV headers](ARCHIVED_CSV_HEADERS.md) record the verbatim source fields for 36 existing tables. Port adapters should map old names to explicit units and identifiers. Do not coerce the historical strings or numeric codes into validated biological results.

## Shared rules

- Common keys: `experiment_id`, `mouse_id`, `movie_id`, `tissue_id`. Add `track_id` for a continuous segment, `cell_id` only for verified identity, and `frame_id`/one-based `frame_index` for time points. A movie/track identifier is not a mouse identifier. A missing mouse identifier forbids inference requiring animal replication.
- `native_timestamp_iso8601` carries a timezone where supplied. Unknown timezone remains unknown. `elapsed_s` is relative to the first native timestamp. `native_frame_id` retains the vendor token.
- Store native pixel coordinates as `native_x_px`, `native_y_px` in x-right/y-down order. Calibrated vectors carry `_um` units. Time carries `_s`, rates carry `_um_s`. Angle columns declare axis convention and degrees. Axial morphology orientation is modulo 180°.
- Use UTF-8, one header, CSV quoting, and literal `NA` for unavailable measurements. Actual zero is reserved for a measured or counted zero. Include `eligible`, `evidence_status` and semicolon-delimited `exclusion_reasons` where applicable. Example reason codes include `unsupported_axes`, `missing_timestamp`, `acquisition_gap`, `identity_ambiguous`, `unsupported_reference`, `epoch_discontinuity`, and `insufficient_matched_controls`.
- Intervals carry both frame IDs and `actual_dt_s`. Store nominal lag separately. Record tissue and cell-center error separately. Diagnostic apparent values survive even when the biological estimate is unavailable. Unresolved movements are never encoded as stationary.

| CSV family | Row grain | Required measurement and evidence fields beyond shared IDs |
|---|---|---|
| movie_metadata | movie | source hash, filename token, axis order and sizes, storage type, significant bits, x/y calibration, confirmed stored channel mapping |
| native_timestamps | movie/frame | native frame token, native timestamp, elapsed seconds, acquisition-gap and payload flags |
| frame_qc | movie/frame/channel | stored index, percentiles, saturation fraction, usability and reason |
| detections | movie/frame/detection | native coordinates, LoG radius px, response, detector settings |
| counts_per_frame | movie/frame | candidate count, usable frame flag, threshold and settings |
| identities and review_decisions | track or reviewed interval | identity status, reviewer, review scope, acceptance window, merge or censor reason |
| track_durations | track | native identity elapsed seconds, summed and longest contiguous CH4-supported seconds, supporting observation fraction |
| trajectories | track/frame | native and local positions, epoch, reference frame ID, identity/landmark evidence, center sensitivity |
| tissue_landmarks | movie/time pair/site | fit/hold-out role, source and target xy, mask and rejection flags, residual px |
| registration_quality | movie/time pair/region/model | transform ID, crop and halo px, support, held-out residual and candidate selection, drift and reset checks |
| multiscale_displacement | track/start frame/end frame | native and tissue vectors, tissue-relative diagnostic vector, apparent magnitude/rate, uncertainty, evidence status |
| measurement_uncertainty | matched cohort or interval | empirical p95, held-out/centroid sensitivities, overlap and disjoint counts, units and grouping |
| motility_parameters | track/segment/lag | eligibility per metric, path length, endpoint and path speeds, max excursion, radius of gyration, arrest fraction |
| directional_metrics and MSD | track/segment/lag | angle convention, turning, directionality/autocorrelation, MSD in µm², effective counts and gate status |
| morphology | track/frame | footprint area µm², aspect ratio, circularity, major axis, native intensity above background, centroid repeatability |
| candidate_movement | track/start frame/end frame | review class, alternate center/model results, supporting controls, expanded tolerance, interpretation |
| cell_summary and movie_summary | cell/movie | denominators, eligible and confirmed counts, scope, biological evidence and missingness |

Transform arrays remain in separate files and are referenced by a manifest row. Save the array axis order, reference domain, field direction, interpolation and support encoding alongside them. Do not derive anatomical directions from unlabeled Hoechst structure.
