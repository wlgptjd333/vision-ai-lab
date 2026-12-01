from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

DATA_ROOT = ROOT / "data" / "day05_student_data"
KEYPOINT_ROOT = ROOT / "data" / "keypoints"
FEATURE_ROOT = ROOT / "data" / "features"
REPORT_ROOT = ROOT / "reports"
RESULT_ROOT = ROOT / "results"
MODEL_ROOT = ROOT / "models"


VIDEO_PATTERN = re.compile(
    r"^(?P<subject>S\d{2})_"
    r"(?P<action>[A-Za-z0-9\-]+)_"
    r"(?P<take>T\d{2})\.avi$"
)


def read_classes() -> dict[int, str]:
    path = DATA_ROOT / "classes.txt"

    if not path.exists():
        raise FileNotFoundError(path)

    mapping = {}

    for index, raw_line in enumerate(
        path.read_text(encoding="utf-8").splitlines()
    ):
        line = raw_line.strip()

        if not line:
            continue

        parts = line.split(maxsplit=1)

        if len(parts) == 2 and parts[0].isdigit():
            class_id = int(parts[0])
            class_name = parts[1].strip()
        else:
            class_id = index
            class_name = line

        mapping[class_id] = class_name

    if not mapping:
        raise RuntimeError("classes.txt가 비어 있습니다.")

    return mapping


def parse_video_name(path: Path) -> dict[str, str]:
    match = VIDEO_PATTERN.match(path.name)

    if match is None:
        raise ValueError(
            f"수업용 파일명 형식이 아닙니다: {path.name}"
        )

    return match.groupdict()


def video_dir(asset_set: str, split: str) -> Path:
    return DATA_ROOT / asset_set / split


def list_videos(asset_set: str, split: str) -> list[Path]:
    directory = video_dir(asset_set, split)

    if not directory.exists():
        return []

    return sorted(directory.glob("*.avi"))


def original_keypoint_dir(
    asset_set: str,
    split: str,
) -> Path:
    path = KEYPOINT_ROOT / asset_set / "original" / split
    path.mkdir(parents=True, exist_ok=True)
    return path


def augmented_keypoint_dir(
    asset_set: str,
    tag: str,
) -> Path:
    path = KEYPOINT_ROOT / asset_set / "augmented" / tag
    path.mkdir(parents=True, exist_ok=True)
    return path


def feature_dir(asset_set: str, tag: str) -> Path:
    path = FEATURE_ROOT / asset_set / tag
    path.mkdir(parents=True, exist_ok=True)
    return path


def report_dir(asset_set: str) -> Path:
    path = REPORT_ROOT / asset_set
    path.mkdir(parents=True, exist_ok=True)
    return path


def result_dir(asset_set: str) -> Path:
    path = RESULT_ROOT / asset_set
    path.mkdir(parents=True, exist_ok=True)
    return path
