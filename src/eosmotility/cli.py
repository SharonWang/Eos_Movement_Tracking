"""The Task 12A command-line entry point."""

import argparse
import importlib.util
import platform
import shutil
import sys

from . import __version__
from .config import ProjectConfig, write_example


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="eosmotility")
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init", help="Write an example configuration to a new file")
    init.add_argument("--config", default="eosmotility.yaml")
    doctor = commands.add_parser("doctor", help="Report discovery status; functional probes are pending")
    doctor.add_argument("--config")
    args = parser.parse_args(argv)
    try:
        if args.command == "init":
            write_example(args.config)
        else:
            if args.config:
                ProjectConfig.from_file(args.config)
                print("Scaffold configuration: valid")
            print(f"Python {platform.python_version()} on {platform.system()}")
            for package in ("numpy", "scipy", "pandas", "cv2", "skimage", "tifffile", "imagecodecs", "matplotlib", "yaml"):
                status = "found" if importlib.util.find_spec(package) else "not found"
                print(f"{package}: {status}")
            for executable in ("java", "javac", "ffmpeg", "Rscript"):
                print(f"{executable}: {'found' if shutil.which(executable) else 'not found'}")
            print("Java/Fiji functional smoke tests: planned")
            print("TIFF access, video rendering and R plotting smoke tests: planned")
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        return 2
    return 0
