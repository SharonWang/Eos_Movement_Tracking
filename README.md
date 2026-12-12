# EosMotility

**EosMotility** is a Python project for measuring fluorescent immune-cell motion relative to nearby tissue in 2D live-imaging movies.

**Development status · Task 12A scaffold (`0.1.0.dev0`).** The source inventory, data model and regression plan are available. The scaffold exposes `init`, configuration validation and a discovery-only `doctor`. The imaging pipeline, full functional probes, notebooks and HPC execution are planned. The Linux environment specification is provisional.

## What the workflow is designed to preserve

- **Native fluorescence and timing.** Preserve calibrated pixels, channel assignments and acquisition timestamps from OIR or TIFF.
- **Reviewed cell identity.** Keep automatic detections and links distinct from accepted identity segments.
- **Local tissue evidence.** Use a validated reference channel and hold out landmarks to evaluate alignment.
- **Uncertainty at each lag.** Keep unresolved and unavailable estimates visible. Report tissue-relative displacement separately from apparent image motion.

## Try the scaffold

In an existing environment with Python 3.13+, setuptools and PyYAML, install from a source checkout and inspect a setup file:

```bash
python -m pip install --no-build-isolation --no-deps -e .
eosmotility --version
eosmotility doctor
eosmotility init --config movie.yaml
```

The example requires you to confirm channel indices before validation. Input and output paths are resolved relative to the configuration file. The initializer preserves existing files.

| Documentation | Contents |
|---|---|
| [Task 12A assessment](docs/TASK12A_PACKAGE_ASSESSMENT.md) | Readiness, technical risks and the Task 12B boundary |
| [Package architecture](docs/PACKAGE_ARCHITECTURE.md) | Module boundaries, stage contracts and provenance |
| [Source inventory](docs/SOURCE_CODE_INVENTORY.csv) / [Module mapping](docs/SCRIPT_TO_MODULE_MAPPING.csv) | Archived source entry points, dependencies and proposed ports |
| [CSV specification](docs/CSV_SCHEMA_SPECIFICATION.md) | Standard tables, keys, units, eligibility and missing values |
| [Linux setup guide](docs/LINUX_INSTALLATION_GUIDE.md) | Proposed Conda and headless Fiji setup |
| [Regression test plan](docs/REGRESSION_TEST_PLAN.md) | Archived targets, tolerances and release checks |
| [Changelog](CHANGELOG.md) | Package and README update history |

Original imaging files and private analysis data stay with the source project. This repository contains package source and portable documentation.
