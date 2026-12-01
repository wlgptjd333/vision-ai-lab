from __future__ import annotations

import argparse
import sys
from pathlib import Path

import cv2
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.day03_common import (
    asset_paths,
    list_images,
    read_classes,
)


EXPECTED_CLASSES = [
    "drill",
    "fire_extinguisher",
    "wet_floor_sign",
]

EXPECTED_COUNTS = {
    "main": {
        "backgrounds": 20,
        "objects_per_class": 5,
    },
    "challenge": {
        "backgrounds": 10,
        "objects_per_class": 3,
    },
}


def parse_args():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--asset-set",
        default="main",
        choices=[
            "main",
            "challenge",
        ],
    )

    return parser.parse_args()


def has_alpha(
    path: Path,
) -> bool:
    with Image.open(path) as image:
        rgba = image.convert(
            "RGBA"
        )

        alpha = rgba.getchannel(
            "A"
        )

        alpha_min, alpha_max = (
            alpha.getextrema()
        )

    return (
        alpha_min < 255
        and alpha_max > 0
    )


def main() -> None:
    args = parse_args()

    classes = read_classes()

    if classes != EXPECTED_CLASSES:
        raise RuntimeError(
            "classes.txt 순서가 "
            "수업 기준과 다릅니다.\n"
            f"현재: {classes}\n"
            f"기준: {EXPECTED_CLASSES}"
        )

    paths = asset_paths(
        args.asset_set
    )

    expected = (
        EXPECTED_COUNTS[
            args.asset_set
        ]
    )

    backgrounds = list_images(
        paths["backgrounds"]
    )

    if len(backgrounds) != (
        expected["backgrounds"]
    ):
        raise RuntimeError(
            "Background 수가 다릅니다.\n"
            f"기대: "
            f"{expected['backgrounds']}\n"
            f"현재: {len(backgrounds)}"
        )

    unreadable = []

    for path in backgrounds:
        image = cv2.imread(
            str(path)
        )

        if image is None:
            unreadable.append(
                path.name
            )

    if unreadable:
        raise RuntimeError(
            "읽을 수 없는 Background: "
            + ", ".join(unreadable)
        )

    print("=" * 60)
    print(
        "Subject 11 - Day 03 Check"
    )
    print("=" * 60)

    print(
        "Asset Set   :",
        args.asset_set,
    )

    print(
        "Backgrounds :",
        len(backgrounds),
    )

    for class_id, class_name in enumerate(
        classes
    ):
        class_dir = (
            paths["objects"]
            / class_name
        )

        object_files = list_images(
            class_dir
        )

        if len(object_files) != (
            expected[
                "objects_per_class"
            ]
        ):
            raise RuntimeError(
                f"{class_name} 수가 "
                "수업 기준과 다릅니다.\n"
                f"기대: "
                f"{expected['objects_per_class']}\n"
                f"현재: {len(object_files)}"
            )

        alpha_bad = [
            path.name
            for path in object_files
            if not has_alpha(path)
        ]

        if alpha_bad:
            raise RuntimeError(
                f"{class_name}에서 "
                "Alpha 문제가 있습니다: "
                + ", ".join(
                    alpha_bad
                )
            )

        print(
            f"Class {class_id} "
            f"{class_name}: "
            f"{len(object_files)} "
            f"/ Alpha OK"
        )

    print("=" * 60)
    print("Day 03 check: READY")


if __name__ == "__main__":
    main()
