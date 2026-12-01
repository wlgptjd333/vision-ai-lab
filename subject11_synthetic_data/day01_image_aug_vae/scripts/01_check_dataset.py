from __future__ import annotations

import argparse
import sys
from pathlib import Path

import cv2


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.day01_common import (
    dataset_paths,
    list_images,
)


def parse_args():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--dataset",
        default="apple",
        choices=["apple", "banana"],
    )

    return parser.parse_args()


def check_group(name, files):
    unreadable = []

    print()
    print(f"[{name}]")
    print("Count:", len(files))

    for path in files:
        image = cv2.imread(str(path))

        if image is None:
            unreadable.append(path.name)

    if files:
        first = cv2.imread(str(files[0]))

        if first is not None:
            height, width = first.shape[:2]

            print(
                "First image size:",
                f"{width} x {height}",
            )

    if unreadable:
        print("Unreadable:", len(unreadable))

    return unreadable


def main() -> None:
    args = parse_args()
    paths = dataset_paths(args.dataset)

    train_files = list_images(
        paths["source_train"]
    )

    test_files = list_images(
        paths["source_test"]
    )

    if not train_files:
        raise RuntimeError(
            "source_train 이미지가 없습니다."
        )

    if not test_files:
        raise RuntimeError(
            "source_test 이미지가 없습니다."
        )

    train_bad = check_group(
        "SOURCE TRAIN",
        train_files,
    )

    test_bad = check_group(
        "SOURCE TEST",
        test_files,
    )

    if train_bad or test_bad:
        raise RuntimeError(
            "읽을 수 없는 이미지가 있습니다."
        )

    print()
    print(
        "Total:",
        len(train_files) + len(test_files),
    )

    print("Dataset check: READY")


if __name__ == "__main__":
    main()
