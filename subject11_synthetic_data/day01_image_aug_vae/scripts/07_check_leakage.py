from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

import pandas as pd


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


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()

    with path.open("rb") as file:
        for chunk in iter(
            lambda: file.read(1024 * 1024),
            b"",
        ):
            digest.update(chunk)

    return digest.hexdigest()


def hash_set(directory: Path) -> set[str]:
    return {
        sha256_file(path)
        for path in list_images(directory)
    }


def main() -> None:
    args = parse_args()
    paths = dataset_paths(args.dataset)

    train_hashes = hash_set(
        paths["split_train"]
    )

    val_hashes = hash_set(
        paths["split_val"]
    )

    test_hashes = hash_set(
        paths["split_test"]
    )

    train_val = (
        train_hashes
        & val_hashes
    )

    train_test = (
        train_hashes
        & test_hashes
    )

    val_test = (
        val_hashes
        & test_hashes
    )

    metadata_path = (
        paths["report"]
        / "synthetic_metadata.csv"
    )

    augmented_source_errors = 0

    if metadata_path.exists():
        metadata = pd.read_csv(
            metadata_path
        )

        if "source_hash" not in metadata.columns:
            raise RuntimeError(
                "Metadata에 source_hash 열이 없습니다."
            )

        for source_hash in metadata[
            "source_hash"
        ]:
            source_is_invalid = (
                source_hash not in train_hashes
                or source_hash in val_hashes
                or source_hash in test_hashes
            )

            if source_is_invalid:
                augmented_source_errors += 1

    leak_count = (
        len(train_val)
        + len(train_test)
        + len(val_test)
        + augmented_source_errors
    )

    report_path = (
        paths["report"]
        / "leakage_check.txt"
    )

    lines = [
        f"dataset={args.dataset}",
        f"train_val_duplicate={len(train_val)}",
        f"train_test_duplicate={len(train_test)}",
        f"val_test_duplicate={len(val_test)}",
        (
            "augmented_source_error="
            f"{augmented_source_errors}"
        ),
        f"leak_count={leak_count}",
    ]

    report_path.write_text(
        "\n".join(lines),
        encoding="utf-8",
    )

    for line in lines:
        print(line)

    if leak_count > 0:
        raise RuntimeError(
            "Data Leakage 후보가 있습니다."
        )

    print("Leakage check: PASS")


if __name__ == "__main__":
    main()
