"""Inventory archived source and document table headers, without exporting values."""
import argparse
import ast
import csv
import hashlib
import re
from pathlib import Path


TASKS = {
    "Motility_Analysis_v2": "8", "Motility_Analysis_v3_CellCentric": "9",
    "Eos_Enumeration_9A": "9A", "Eos_Motility_9B": "9B",
    "Task10_Eos_Motility": "10", "Task11_Eos_All33": "11",
}
EARLY_TASKS = {
    "OirMetadata": "0", "ValidateOir": "1A", "InspectOirTemporalQuality": "1A",
    "uc01_motion_pilot": "2", "evaluate_uc01_pilot": "2", "verify_uc01_pilot_pixels": "2",
    "reproduce_uc01_pilot": "3", "uc01_full_registration": "3", "export_uc01_full_series": "3",
    "task3_contract_check": "3", "verify_task3_delivery": "3",
    "Uc01TrackMateDetection": "4", "Uc01MemoryPreferencesFactory": "4",
    "uc01_trackability_prepare": "4", "uc01_trackability_audit": "4",
    "uc01_manual_trajectory_review": "4", "summarize_uc01_trackability": "4",
    "CrossMovieTrackMateDetection": "5", "cross_movie_registration_pilot": "5",
    "cross_movie_trackability_audit": "5", "summarize_cross_movie_feasibility": "5",
    "uc01_empirical_motion_error": "5", "uc01_candidate_migration_validation": "6",
}
RULES = [
    (r"oir|import_validation", "io.metadata;io.images;qc.raw", "port headless reader and pixel/timestamp validation"),
    (r"memorypreferences", "io.fiji;provenance", "reuse in-memory Java preferences adapter"),
    (r"trackmate|enumeratenative", "detection.log;io.fiji", "parameterize movie axes, radius and response"),
    (r"trackability_prepare|trackability_audit|enumerate_tracks|manual_trajectory|review_candidates|make_review", "tracking.identity;review;qc.raw",
     "extract appearance and tissue-assisted linking; keep review input immutable"),
    (r"full_registration|registration_pilot|motion_pilot|evaluate_uc01|cellcentric|extend_task11", "registration.local;registration.validation;io.timestamps;segmentation",
     "extract array kernels; inject dataset and paths rather than shared globals"),
    (r"candidate_migration|empirical_motion|final_checks|review_9b_flags", "uncertainty;displacement;metrics;morphology",
     "preserve lag matching, held-out sensitivity and candidate eligibility"),
    (r"annotate|candidate_summary", "review;reporting", "preserve adjudication as separate evidence"),
    (r"summarize|analyze_uc01|combine", "batch;metrics;morphology;reporting;visualization",
     "separate analysis aggregation from plotting and dataset-specific orchestration"),
    (r"archive|render|plot|figure|export", "visualization;io.images;reporting", "replace fixed paths and external executable discovery"),
    (r"reproduce|verify|contract|readout", "provenance;benchmarks", "port fixtures and versioned equivalence checks"),
]
SOURCE_SUFFIXES = {".py", ".java", ".ps1", ".r", ".sh", ".ijm", ".ipynb"}
PORTABILITY = {
    "Windows drive path": r"(?i)(?<![a-z0-9])[a-z]:[\\/]",
    "Windows tool executable": r"(?i)(?:python|ffmpeg|ffprobe|java|javac|fiji[\w-]*)\.exe",
    "PowerShell invocation": r"\$env:|Set-Location|Get-ChildItem",
    "Source-tree imports": r"sys\.path\.insert|runpy\.run_path",
    "Fixed dataset identifier": r"\b(?:UC01|LC01|SI01|UC02)\b",
    "Fixed acquisition shape": r"\b640\b|\b202\b",
}
TABLES = {
    "Inputs and metadata": ["02_metadata/input_file_manifest.csv","02_metadata/pixel_import_validation.csv",
        "02_metadata/channel_identity_assessment.csv","05_motion_correction/Landmark_QC/UC01_acquisition_times.csv",
        "07_tracking/LC01_trackability_QC/LC01_native_time.csv","04_raw_QC/Channel_intensity/plane_statistics.csv",
        "04_raw_QC/Channel_intensity/temporal_quality.csv"],
    "Detection and reviewed identity": ["Eos_Enumeration_9A/UC01_LoG.csv", "Eos_Enumeration_9A/Eos_per_frame.csv",
        "Eos_Enumeration_9A/Eos_identity_observations.csv", "Eos_Enumeration_9A/Eos_identity_tracks.csv",
        "Eos_Enumeration_9A/identity_review_decisions.csv","Eos_Enumeration_9A/Eos_reviewed_identity_clips.csv",
        "Eos_Enumeration_9A/Eos_track_duration_summary.csv","Eos_Enumeration_9A/Eos_tracking_quality.csv"],
    "Registration": ["05_motion_correction/UC01_full_series/UC01_frame_quality.csv",
        "05_motion_correction/UC01_full_series/UC01_transformation_manifest.csv",
        "05_motion_correction/UC01_full_series/UC01_full_series_validation.csv",
        "Eos_Motility_9B/checkpoints/UC01-00101_model_qc.csv","Eos_Motility_9B/checkpoints/UC01-00101_control_patches.csv",
        "Eos_Motility_9B/native_crop_coordinates.csv","Eos_Motility_9B/Eos_cellcentric_trajectories.csv"],
    "Uncertainty and outputs": ["08_quantification/UC01_measurement_error_calibration.csv",
        "08_quantification/UC01_block_uncertainty_sensitivity.csv","Motility_Analysis_v2/lag_eligibility_and_MSD.csv",
        "Eos_Motility_9B/Eos_multiscale_displacement.csv","Eos_Motility_9B/Eos_multiscale_uncertainty.csv",
        "Eos_Motility_9B/Eos_motility_metrics.csv","Eos_Motility_9B/short_interval_candidate_sensitivity.csv",
        "Task10_Eos_Motility/candidate_event_summary.csv","Task10_Eos_Motility/native_morphology_and_intensity.csv",
        "Task10_Eos_Motility/Eos_preliminary_motility_summary.csv","Task11_Eos_All33/Eos_all33_cell_summary.csv",
        "Task11_Eos_All33/Cross_movie_motility_feasibility.csv","Task11_Eos_All33/Eos_all33_multiscale_displacement.csv",
        "Task11_Eos_All33/Eos_all33_morphology.csv"],
}


def python_symbols(text, path):
    tree = ast.parse(text, filename=path)
    imports = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.update(name.name for name in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module)
    defs = [node.name for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
    return sorted(imports), defs


def summarize(path, archive):
    rel = path.relative_to(archive)
    code = path.read_text(encoding="utf-8-sig")
    if path.suffix == ".py":
        imports, symbols = python_symbols(code, rel.as_posix())
    else:
        imports = re.findall(r"(?m)^import ([\w.*]+);", code)
        symbols = re.findall(r"\b(?:class|void|boolean|int|double)\s+(\w+)\s*(?=[({])", code)
    hits = []
    for label, pattern in PORTABILITY.items():
        lines = [str(i) for i, line in enumerate(code.splitlines(), 1) if re.search(pattern, line)]
        if lines:
            hits.append(f"{label}: {','.join(lines[:8])}" + (" +" if len(lines) > 8 else ""))
    phase = TASKS.get(rel.parts[0], EARLY_TASKS.get(path.stem, "7/presentation"))
    label, note = next(((module, decision) for p, module, decision in RULES
                        if re.search(p, path.stem, re.I)), ("provenance", "archive utility; review for selective reuse"))
    if path.suffix == ".ps1":
        label, note = "batch;provenance", "retain as archived reference; replace execution with POSIX/SLURM"
    source = {"source_path": rel.as_posix(), "task": phase}
    inventory = dict(source, sha256=hashlib.sha256(path.read_bytes()).hexdigest(), language=path.suffix[1:],
                     imports=";".join(imports), top_level_symbols=";".join(symbols), portability_findings=" | ".join(hits))
    mapping = dict(source, proposed_modules=label, reuse_decision=note, scope="planned; not ported in Task 12A")
    return inventory, mapping


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--docs", type=Path, required=True)
    args = parser.parse_args()
    eligible = []
    for p in args.archive.rglob("*"):
        rel = p.relative_to(args.archive)
        if any(part in {"EosMotility_Package", "python-venv-probe", "__pycache__", ".git"}
               for part in rel.parts):
            continue
        if p.is_file() and p.suffix.lower() in SOURCE_SUFFIXES:
            eligible.append(p)
    a, b = zip(*(summarize(p, args.archive) for p in sorted(eligible)))
    write_csv(args.docs / "SOURCE_CODE_INVENTORY.csv", a)
    write_csv(args.docs / "SCRIPT_TO_MODULE_MAPPING.csv", b)
    lines = ["# Archived CSV headers", "", "Headers reproduced verbatim in source order. No rows or input paths from the data fields are exported.", ""]
    for group, paths in TABLES.items():
        lines.extend([f"## {group}", ""])
        for path in paths:
            with (args.archive / path).open(encoding="utf-8-sig", newline="") as stream:
                fields = next(csv.reader(stream))
            lines.extend([f"### `{path}`", "", "```text", ",".join(fields), "```", ""])
    (args.docs / "ARCHIVED_CSV_HEADERS.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"Inventoried {len(a)} source files and {sum(map(len, TABLES.values()))} archived table headers.")


if __name__ == "__main__":
    main()
