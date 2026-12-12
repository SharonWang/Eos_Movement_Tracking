# Proposed Linux HPC installation

Task 12A supplies a **proposed** conda-forge environment. It has not been solved or run on Linux. Python 3.13 and OpenJDK 21 follow the archived major/minor versions. Fiji Bio-Formats 8.5.0 and TrackMate 8.1.6 are the initial reference versions. The Windows archive is the source of those version targets.

## Stage dependencies on a networked node

Use an existing Conda installation or download the verified Linux x86-64 Miniforge installer. Install into a user-writable project or scratch prefix. An unattended prefix install avoids shell initialization. Follow the cluster policy and verify the installer checksum against its release assets. [Miniforge download and install](https://conda-forge.org/download/) · [Miniforge release assets](https://github.com/conda-forge/miniforge/releases)

```bash
export PROJECT=/path/to/writable/project
mkdir -p "$PROJECT"/{tools,conda-pkgs,tmp,cache,mpl,analysis}
bash Miniforge3-Linux-x86_64.sh -b -p "$PROJECT/tools/miniforge"
source "$PROJECT/tools/miniforge/etc/profile.d/conda.sh"
export CONDA_PKGS_DIRS="$PROJECT/conda-pkgs"
export TMPDIR="$PROJECT/tmp" XDG_CACHE_HOME="$PROJECT/cache" MPLCONFIGDIR="$PROJECT/mpl"
export PIP_CACHE_DIR="$PROJECT/cache/pip"
conda env create --prefix "$PROJECT/tools/eosmotility-env" --file environment.yml
conda activate "$PROJECT/tools/eosmotility-env"
python -m pip install --no-build-isolation --no-deps .
eosmotility doctor
```

1. Download a Linux x86-64 Fiji distribution and extract it to a user-owned tooling prefix. Keep a separate test copy if plugin changes are needed. Locate the distribution's JAR roots rather than assuming a launcher filename or flat layout. Verify Bio-Formats and TrackMate versions and their supporting JARs. If the reference versions are unavailable together, capture the resolved versions and rerun regressions. [Fiji Linux downloads](https://imagej.net/software/fiji/downloads) · [Bio-Formats update site](https://imagej.net/list-of-update-sites/) · [TrackMate](https://imagej.net/plugins/trackmate/)
2. Confirm the activated prefix supplies `java` and `javac` from JDK 21, FFmpeg and Rscript. The supplied environment includes the plotting packages. Fiji runs through compiled Bio-Formats/TrackMate Java entry points, with an explicit classpath and project-owned temporary, preference and log directories. Use `-Djava.awt.headless=true` and the in-memory preference adapter during the port. Verify any Java module or Fiji patcher flags against the actual JAR distribution. No GUI macro is required for the intended analysis. Fiji GUI can be used separately for optional visual review on a workstation.
3. Record `conda list --explicit`, Java/Fiji JAR hashes, plugin versions, and the successful smoke/regression logs from the target Linux node. Stage the solved prefix, JARs and package artifacts before running offline. Schedule jobs only after proving the tools run with networking disabled.

## Scope of the scaffold

`eosmotility doctor` reports import and executable **discovery**. The future functional command must import packages, compile Java, find Fiji JARs, read a fixture headlessly, run a TrackMate LoG fixture, access TIFF, render and decode a video, and render R plots. The full analysis commands, notebook execution, batch orchestration and SLURM launchers are Task 12B work. Use per-job writable scratch and explicit thread limits when those are implemented. No versions have been locked for Linux in Task 12A.
