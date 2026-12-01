from __future__ import annotations

import argparse
import csv
import random
import shutil
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.day01_common import (
    dataset_paths,
    list_images,
)


SEED = 42
VAL_RATIO = 0.15


def parse_args():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--dataset",
        default="apple",
        choices=["apple", "banana"],
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=SEED,
    )

    parser.add_argument(
        "--val-ratio",
        type=float,
        default=VAL_RATIO,
    )

    return parser.parse_args()


def reset_directory(directory: Path) -> None:
    if directory.exists():
        shutil.rmtree(directory)

    directory.mkdir(
        parents=True,
        exist_ok=True,
    )


def copy_files(
    files,
    target_dir,
    split_name,
    rows,
):
    for source_path in files:
        target_path = (
            target_dir
            / source_path.name
        )

        shutil.copy2(
            source_path,
            target_path,
        )

        rows.append(
            {
                "file": source_path.name,
                "source_group": (
                    source_path.parent.name
                ),
                "split": split_name,
            }
        )


def main() -> None:
    args = parse_args()

    if not 0 < args.val_ratio < 1:
        raise ValueError(
            "--val-ratio는 0보다 크고 1보다 작아야 합니다."
        )

    paths = dataset_paths(
        args.dataset
    )

    source_train = list_images(
        paths["source_train"]
    )

    source_test = list_images(
        paths["source_test"]
    )

    if len(source_train) < 10:
        raise RuntimeError(
            "source_train 이미지가 너무 적습니다."
        )

    if not source_test:
        raise RuntimeError(
            "source_test 이미지가 없습니다."
        )

    rng = random.Random(
        args.seed
    )

    shuffled = source_train.copy()
    rng.shuffle(shuffled)

    val_count = int(
        len(shuffled)
        * args.val_ratio
    )

    val_count = max(
        1,
        min(
            val_count,
            len(shuffled) - 1,
        ),
    )

    val_files = shuffled[:val_count]
    train_files = shuffled[val_count:]
    test_files = source_test

    reset_directory(
        paths["split_train"]
    )

    reset_directory(
        paths["split_val"]
    )

    reset_directory(
        paths["split_test"]
    )

    rows = []

    copy_files(
        train_files,
        paths["split_train"],
        "train",
        rows,
    )

    copy_files(
        val_files,
        paths["split_val"],
        "val",
        rows,
    )

    copy_files(
        test_files,
        paths["split_test"],
        "test",
        rows,
    )

    report_path = (
        paths["report"]
        / "split_manifest.csv"
    )

    with report_path.open(
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "file",
                "source_group",
                "split",
            ],
        )

        writer.writeheader()
        writer.writerows(rows)

    print("=" * 60)
    print("Dataset Split Completed")
    print("=" * 60)

    print("Dataset :", args.dataset)
    print("Train   :", len(train_files))
    print("Val     :", len(val_files))
    print("Test    :", len(test_files))
    print("Seed    :", args.seed)

    print()
    print("Manifest:", report_path)


if __name__ == "__main__":
    main()
