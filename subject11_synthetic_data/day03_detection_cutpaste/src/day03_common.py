from __future__ import annotations

import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

DATA_ROOT = (
    ROOT
    / "data"
    / "day03_student_data"
)

CLASS_FILE = DATA_ROOT / "classes.txt"

VALID_EXTENSIONS = {
    ".jpg",
    ".jpeg",
    ".png",
    ".bmp",
}


def list_images(
    directory: Path,
) -> list[Path]:
    if not directory.exists():
        return []

    return sorted(
        path
        for path in directory.iterdir()
        if path.is_file()
        and path.suffix.lower()
        in VALID_EXTENSIONS
    )


def read_classes() -> list[str]:
    if not CLASS_FILE.exists():
        raise FileNotFoundError(
            CLASS_FILE
        )

    classes = [
        line.strip()
        for line
        in CLASS_FILE.read_text(
            encoding="utf-8"
        ).splitlines()
        if line.strip()
    ]

    if not classes:
        raise RuntimeError(
            "classes.txt가 비어 있습니다."
        )

    return classes


def asset_paths(
    asset_set: str,
) -> dict[str, Path]:
    if asset_set not in {
        "main",
        "challenge",
    }:
        raise ValueError(
            f"지원하지 않는 asset_set: "
            f"{asset_set}"
        )

    root = DATA_ROOT / asset_set

    return {
        "root": root,
        "backgrounds": (
            root / "backgrounds"
        ),
        "objects": (
            root / "objects"
        ),
    }


def experiment_paths(
    asset_set: str,
    tag: str,
) -> dict[str, Path]:
    if not tag.strip():
        raise ValueError(
            "tag는 비어 있을 수 없습니다."
        )

    dataset_root = (
        ROOT
        / "dataset"
        / asset_set
        / tag
    )

    result_root = (
        ROOT
        / "results"
        / asset_set
        / tag
    )

    report_root = (
        ROOT
        / "reports"
        / asset_set
    )

    paths = {
        "images": (
            dataset_root
            / "images"
        ),
        "labels": (
            dataset_root
            / "labels"
        ),
        "visualized": (
            result_root
            / "visualized"
        ),
        "report": report_root,
    }

    report_root.mkdir(
        parents=True,
        exist_ok=True,
    )

    return paths


def reset_directory(
    directory: Path,
) -> None:
    if directory.exists():
        shutil.rmtree(
            directory
        )

    directory.mkdir(
        parents=True,
        exist_ok=True,
    )
