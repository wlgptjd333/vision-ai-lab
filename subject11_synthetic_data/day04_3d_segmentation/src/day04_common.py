from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

DATA_ROOT = (
    ROOT
    / "data"
    / "day04_student_data"
)


def load_json(path: Path):
    if not path.exists():
        raise FileNotFoundError(path)

    with path.open(
        "r",
        encoding="utf-8",
    ) as file:
        return json.load(file)


def asset_root(asset_set: str) -> Path:
    if asset_set not in {
        "main",
        "challenge",
    }:
        raise ValueError(
            f"지원하지 않는 asset_set: {asset_set}"
        )

    return DATA_ROOT / asset_set


def data_config(asset_set: str) -> dict:
    return load_json(
        asset_root(asset_set)
        / "data_config.json"
    )


def bop_dataset_path(asset_set: str) -> Path:
    return (
        asset_root(asset_set)
        / "bop"
        / "ycbv"
    )


def object_map() -> dict:
    return load_json(
        DATA_ROOT
        / "object_map.json"
    )


def lesson_objects(
    asset_set: str,
) -> list[dict]:
    mapping = object_map()

    return [
        item
        for item in mapping["objects"]
        if item["usage"] == asset_set
    ]


def real_reference_root(
    asset_set: str,
) -> Path:
    return (
        asset_root(asset_set)
        / "real_reference"
    )


def result_root(
    asset_set: str,
    tag: str,
) -> Path:
    path = (
        ROOT
        / "results"
        / asset_set
        / tag
    )

    path.mkdir(
        parents=True,
        exist_ok=True,
    )

    return path


def report_root(
    asset_set: str,
) -> Path:
    path = (
        ROOT
        / "reports"
        / asset_set
    )

    path.mkdir(
        parents=True,
        exist_ok=True,
    )

    return path
