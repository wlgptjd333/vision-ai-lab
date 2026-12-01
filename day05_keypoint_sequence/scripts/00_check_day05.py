from __future__ import annotations

import argparse
import sys
from pathlib import Path

import cv2


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.day05_common import (
    list_videos,
    parse_video_name,
    read_classes,
)


EXPECTED = {
    "main": {
        "train": {
            "count": 24,
            "subjects": {"S11", "S12", "S13", "S14"},
        },
        "val": {
            "count": 12,
            "subjects": {"S19", "S20"},
        },
        "test": {
            "count": 12,
            "subjects": {"S02", "S03"},
        },
    },
    "challenge": {
        "train": {
            "count": 12,
            "subjects": {"S15", "S16"},
        },
        "val": {
            "count": 6,
            "subjects": {"S21"},
        },
        "test": {
            "count": 6,
            "subjects": {"S05"},
        },
    },
}


def parse_args():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--asset-set",
        default="all",
        choices=["main", "challenge", "all"],
    )

    return parser.parse_args()


def check_video(
    path: Path,
) -> tuple[float, int, int, int]:
    capture = cv2.VideoCapture(str(path))

    if not capture.isOpened():
        raise RuntimeError(
            f"영상을 열 수 없습니다: {path}"
        )

    fps = float(
        capture.get(cv2.CAP_PROP_FPS)
    )

    frames = int(
        capture.get(cv2.CAP_PROP_FRAME_COUNT)
    )

    width = int(
        capture.get(cv2.CAP_PROP_FRAME_WIDTH)
    )

    height = int(
        capture.get(cv2.CAP_PROP_FRAME_HEIGHT)
    )

    capture.release()

    if (
        fps <= 0
        or frames <= 0
        or width <= 0
        or height <= 0
    ):
        raise RuntimeError(
            f"영상 정보가 비정상입니다: {path.name}"
        )

    return fps, frames, width, height


def check_asset_set(
    asset_set: str,
) -> None:
    classes = read_classes()

    expected_classes = {
        0: "boxing",
        1: "handwaving",
        2: "handclapping",
    }

    if classes != expected_classes:
        raise RuntimeError(
            "classes.txt가 수업 기준과 다릅니다.\n"
            f"현재: {classes}\n"
            f"기준: {expected_classes}"
        )

    split_subjects = {}

    print("=" * 68)
    print(f"Day05 Data Check - {asset_set}")
    print("=" * 68)

    for split in ["train", "val", "test"]:
        videos = list_videos(
            asset_set,
            split,
        )

        expected = EXPECTED[
            asset_set
        ][split]

        if len(videos) != expected["count"]:
            raise RuntimeError(
                f"{asset_set}/{split} 수가 "
                "수업 기준과 다릅니다.\n"
                f"기대: {expected['count']}\n"
                f"현재: {len(videos)}"
            )

        subjects = set()
        actions = set()
        takes = set()

        for path in videos:
            info = parse_video_name(path)

            subjects.add(
                info["subject"]
            )

            actions.add(
                info["action"]
            )

            takes.add(
                info["take"]
            )

            check_video(path)

        if subjects != expected["subjects"]:
            raise RuntimeError(
                f"{asset_set}/{split} Subject가 "
                "수업 기준과 다릅니다.\n"
                f"현재: {sorted(subjects)}"
            )

        if actions != {
            "boxing",
            "handwaving",
            "handclapping",
        }:
            raise RuntimeError(
                f"{asset_set}/{split} Action 구성이 "
                "수업 기준과 다릅니다."
            )

        if takes != {"T01", "T02"}:
            raise RuntimeError(
                f"{asset_set}/{split} T ID가 "
                "수업 기준과 다릅니다."
            )

        split_subjects[split] = subjects

        fps, _, width, height = (
            check_video(videos[0])
        )

        print(
            f"{split:5s}: "
            f"{len(videos):2d} videos / "
            f"Subjects {sorted(subjects)} / "
            f"FPS {fps:.2f} / "
            f"Size {width}x{height}"
        )

    if (
        split_subjects["train"] & split_subjects["val"]
        or split_subjects["train"] & split_subjects["test"]
        or split_subjects["val"] & split_subjects["test"]
    ):
        raise RuntimeError(
            f"{asset_set}에서 Subject Leakage가 있습니다."
        )

    print("Subject Leakage: NONE")


def main() -> None:
    args = parse_args()

    asset_sets = (
        ["main", "challenge"]
        if args.asset_set == "all"
        else [args.asset_set]
    )

    for asset_set in asset_sets:
        check_asset_set(asset_set)

    print("=" * 68)
    print("Day05 data check: READY")


if __name__ == "__main__":
    main()
