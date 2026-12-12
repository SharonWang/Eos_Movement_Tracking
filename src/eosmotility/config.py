"""Explicit setup inputs for the initial scaffold."""

from collections.abc import Mapping
from dataclasses import dataclass
from importlib.resources import files
from pathlib import Path

import yaml


@dataclass(frozen=True)
class ProjectConfig:
    input: Path
    output: Path
    movie_id: str
    cell_channel: int
    tissue_channel: int

    @classmethod
    def from_file(cls, path: Path | str) -> "ProjectConfig":
        source = Path(path).resolve()
        with source.open(encoding="utf-8-sig") as stream:
            try:
                data = yaml.safe_load(stream)
            except yaml.YAMLError as error:
                raise ValueError(f"Invalid YAML configuration in {source}") from error
        return cls.from_mapping(data, source.parent)

    @classmethod
    def from_mapping(cls, data: object, base: Path) -> "ProjectConfig":
        keys = {"input", "output", "movie_id", "channels"}
        if not isinstance(data, Mapping) or set(data) != keys:
            raise ValueError("Configuration must contain input, output, movie_id and channels")
        for name in ("input", "output", "movie_id"):
            if not isinstance(data[name], str) or not data[name].strip():
                raise ValueError(f"{name} must be a non-empty string")
        channels = data["channels"]
        if not isinstance(channels, Mapping) or set(channels) != {"cell", "tissue", "confirmed"}:
            raise ValueError("Provide cell, tissue and confirmed in channels")
        cell, tissue = channels["cell"], channels["tissue"]
        if any(type(index) is not int or index < 0 for index in (cell, tissue)) or cell == tissue:
            raise ValueError("Cell and tissue must have different nonnegative stored channel indices")
        if channels["confirmed"] is not True:
            raise ValueError("Confirm channel assignments from acquisition records before proceeding")
        return cls((base / data["input"]).resolve(), (base / data["output"]).resolve(),
                   data["movie_id"], cell, tissue)


def write_example(target: Path | str) -> None:
    source = files("eosmotility").joinpath("example.yaml")
    with Path(target).open("x", encoding="utf-8") as stream:
        stream.write(source.read_text(encoding="utf-8-sig"))
